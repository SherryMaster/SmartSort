import logging
import re
from typing import List, Dict, Tuple, Optional
from pathlib import Path

try:
    from src.utils.validators import Validators
except ModuleNotFoundError:
    from utils.validators import Validators

logger = logging.getLogger(__name__)

class Rule:
    """Represents categorization rules"""
    
    def __init__(self, pattern: str, category: str, rule_type: str = "extension") -> None:
        """Initialize a Rule with a pattern, category, and type."""
        
        self.pattern = pattern.lower()
        self.category = category
        self.rule_type = rule_type
        
        if self.rule_type == "regex":
            try:
                self.compiled_pattern = re.compile(self.pattern, re.IGNORECASE)
            except re.error as e:
                logger.error(f"Invalid regex pattern: {self.pattern} - {e}")
                self.compiled_pattern = None
    
    def matches(self, filename: str) -> bool:
        """Check if the rule matches the given file path."""
        
        if self.rule_type == "extension":
            ext = Path(filename).suffix.lower().strip('.')
            return ext == self.pattern.lower()
        elif self.rule_type == "regex":
            if self.compiled_pattern is None:
                return False
            return bool(self.compiled_pattern.search(filename))
        return False

class RuleEngine:
    """Categorizes files based on predefined and custom rules."""
    
    def __init__(self, default_categories: Optional[Dict[str, List[str]]] = None):
        """Initialize the RuleEngine with default categories."""
        
        self.rules = []
        self.categories = set()
        
        if default_categories:
            for category, extensions in default_categories.items():
                for ext in extensions:
                    self.add_extension_rule(ext, category)
    
    def add_extension_rule(self, extension: str, category: str) -> bool:
        """Add extension based rule."""
        
        try:
            valid_extension, extension_error = Validators.validate_extension(extension)
            if not valid_extension:
                logger.error(f"Rejected extension rule '{extension}': {extension_error}")
                return False

            valid_category, category_error = Validators.validate_category_name(category)
            if not valid_category:
                logger.error(f"Rejected category '{category}': {category_error}")
                return False

            new_rule = Rule(pattern=extension, category=category, rule_type="extension")
            self.rules.append(new_rule)
            self.categories.add(category)
            logger.info(f"Added extension rule: {extension} -> {category}")
            return True
        except Exception as e:
            logger.error(f"Error adding extension rule: {e}")
            return False
    
    def categorize_file(self, filename: str) -> Optional[str]:
        """Categorize a file based on the defined rules."""
        
        filename = Path(filename).name  # Get the file name without the path
        
        for rule in self.rules:
            if rule.matches(filename):
                return rule.category
        
        return None
    
    def get_destination_path(self, filename: str, base_directory: str) -> Optional[str]:
        """Get the destination path for a file based on its category."""
        
        category = self.categorize_file(filename)
        if category is None:
            return None
        return str(Path(base_directory) / category / Path(filename).name)
    
    def get_all_categories(self) -> List[str]:
        """Get a list of all categories."""
        
        return sorted(list(self.categories))