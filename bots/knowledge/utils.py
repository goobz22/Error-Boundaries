"""
Utility functions for the Knowledge Base system.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional


def load_json_concepts(file_path: str) -> List[Dict[str, Any]]:
    """
    Load concepts from a JSON file.

    Args:
        file_path: Path to JSON file

    Returns:
        List of concept dictionaries
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data.get('concepts', [])


def save_json_concepts(file_path: str, concepts: List[Dict[str, Any]]):
    """
    Save concepts to a JSON file.

    Args:
        file_path: Path to JSON file
        concepts: List of concept dictionaries
    """
    data = {'concepts': concepts}
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


def validate_concept(concept: Dict[str, Any]) -> tuple[bool, Optional[str]]:
    """
    Validate a concept dictionary.

    Args:
        concept: Concept dictionary

    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = ['id', 'type', 'category', 'description']

    for field in required_fields:
        if field not in concept:
            return False, f"Missing required field: {field}"

    if not isinstance(concept['id'], str) or not concept['id']:
        return False, "Field 'id' must be a non-empty string"

    if not isinstance(concept['description'], str):
        return False, "Field 'description' must be a string"

    return True, None


def merge_concepts(base_concepts: List[Dict[str, Any]],
                  new_concepts: List[Dict[str, Any]],
                  overwrite: bool = False) -> List[Dict[str, Any]]:
    """
    Merge two lists of concepts.

    Args:
        base_concepts: Base concept list
        new_concepts: New concepts to add
        overwrite: If True, overwrite existing concepts with same ID

    Returns:
        Merged concept list
    """
    # Create ID lookup
    base_dict = {c['id']: c for c in base_concepts}

    for concept in new_concepts:
        concept_id = concept.get('id')
        if not concept_id:
            continue

        if concept_id in base_dict and not overwrite:
            # Skip if already exists and not overwriting
            continue

        base_dict[concept_id] = concept

    return list(base_dict.values())


def filter_concepts(concepts: List[Dict[str, Any]],
                   category: Optional[str] = None,
                   concept_type: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Filter concepts by category and/or type.

    Args:
        concepts: List of concepts
        category: Filter by category (optional)
        concept_type: Filter by type (optional)

    Returns:
        Filtered concept list
    """
    filtered = concepts

    if category:
        filtered = [c for c in filtered if c.get('category') == category]

    if concept_type:
        filtered = [c for c in filtered if c.get('type') == concept_type]

    return filtered


def find_concept_by_id(concepts: List[Dict[str, Any]],
                      concept_id: str) -> Optional[Dict[str, Any]]:
    """
    Find a concept by ID.

    Args:
        concepts: List of concepts
        concept_id: Concept ID to find

    Returns:
        Concept dictionary or None
    """
    for concept in concepts:
        if concept.get('id') == concept_id:
            return concept
    return None


def get_concept_relationships(concept: Dict[str, Any]) -> Dict[str, List[str]]:
    """
    Extract all relationships from a concept.

    Args:
        concept: Concept dictionary

    Returns:
        Dictionary mapping relationship types to concept IDs
    """
    relationships = {}

    if 'related_to' in concept:
        relationships['related_to'] = concept['related_to']

    if 'required_components' in concept:
        relationships['requires_component'] = concept['required_components']

    if 'dependencies' in concept:
        relationships['depends_on'] = concept['dependencies']

    return relationships


def get_all_categories(concepts: List[Dict[str, Any]]) -> List[str]:
    """
    Get all unique categories from concepts.

    Args:
        concepts: List of concepts

    Returns:
        List of unique categories
    """
    categories = set()
    for concept in concepts:
        if 'category' in concept:
            categories.add(concept['category'])
    return sorted(list(categories))


def get_all_types(concepts: List[Dict[str, Any]]) -> List[str]:
    """
    Get all unique types from concepts.

    Args:
        concepts: List of concepts

    Returns:
        List of unique types
    """
    types = set()
    for concept in concepts:
        if 'type' in concept:
            types.add(concept['type'])
    return sorted(list(types))


def generate_concept_summary(concepts: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generate a summary of a concept list.

    Args:
        concepts: List of concepts

    Returns:
        Summary dictionary
    """
    categories = {}
    types = {}

    for concept in concepts:
        category = concept.get('category', 'unknown')
        concept_type = concept.get('type', 'unknown')

        categories[category] = categories.get(category, 0) + 1
        types[concept_type] = types.get(concept_type, 0) + 1

    return {
        'total_concepts': len(concepts),
        'categories': categories,
        'types': types,
        'has_descriptions': sum(1 for c in concepts if c.get('description')),
        'has_examples': sum(1 for c in concepts if c.get('example')),
        'has_relationships': sum(1 for c in concepts if c.get('related_to'))
    }


def export_concepts_to_markdown(concepts: List[Dict[str, Any]],
                               output_path: str):
    """
    Export concepts to a Markdown documentation file.

    Args:
        concepts: List of concepts
        output_path: Path to output Markdown file
    """
    lines = ["# Concepts Documentation\n"]

    # Group by category
    categories = {}
    for concept in concepts:
        category = concept.get('category', 'Uncategorized')
        if category not in categories:
            categories[category] = []
        categories[category].append(concept)

    # Generate markdown
    for category, cat_concepts in sorted(categories.items()):
        lines.append(f"\n## {category.replace('_', ' ').title()}\n")

        for concept in sorted(cat_concepts, key=lambda c: c.get('id', '')):
            concept_id = concept.get('id', 'unknown')
            concept_type = concept.get('type', 'unknown')
            description = concept.get('description', 'No description')

            lines.append(f"### {concept_id}\n")
            lines.append(f"**Type:** {concept_type}\n")
            lines.append(f"\n{description}\n")

            # Related concepts
            if 'related_to' in concept and concept['related_to']:
                lines.append(f"\n**Related to:** {', '.join(concept['related_to'])}\n")

            # Required components
            if 'required_components' in concept and concept['required_components']:
                lines.append(f"\n**Required components:** {', '.join(concept['required_components'])}\n")

            lines.append("\n---\n")

    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)


def search_concepts_by_keyword(concepts: List[Dict[str, Any]],
                               keyword: str) -> List[Dict[str, Any]]:
    """
    Simple keyword search through concepts.

    Args:
        concepts: List of concepts
        keyword: Keyword to search for

    Returns:
        List of matching concepts
    """
    keyword_lower = keyword.lower()
    matches = []

    for concept in concepts:
        # Check ID
        if keyword_lower in concept.get('id', '').lower():
            matches.append(concept)
            continue

        # Check description
        if keyword_lower in concept.get('description', '').lower():
            matches.append(concept)
            continue

        # Check type and category
        if keyword_lower in concept.get('type', '').lower():
            matches.append(concept)
            continue

        if keyword_lower in concept.get('category', '').lower():
            matches.append(concept)
            continue

    return matches


def create_concept_template(concept_id: str,
                           category: str,
                           concept_type: str) -> Dict[str, Any]:
    """
    Create a template for a new concept.

    Args:
        concept_id: Concept identifier
        category: Category name
        concept_type: Type name

    Returns:
        Concept template dictionary
    """
    return {
        "id": concept_id,
        "type": concept_type,
        "category": category,
        "description": "TODO: Add description",
        "related_to": [],
        "required_components": [],
        "example": {}
    }


def batch_validate_concepts(concepts: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Validate multiple concepts and return a report.

    Args:
        concepts: List of concepts to validate

    Returns:
        Validation report
    """
    report = {
        'total': len(concepts),
        'valid': 0,
        'invalid': 0,
        'errors': []
    }

    for i, concept in enumerate(concepts):
        is_valid, error = validate_concept(concept)

        if is_valid:
            report['valid'] += 1
        else:
            report['invalid'] += 1
            report['errors'].append({
                'index': i,
                'concept_id': concept.get('id', 'unknown'),
                'error': error
            })

    return report
