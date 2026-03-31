import logging
import re
from typing import List, Dict, Optional, Any
from pathlib import Path

try:
    from src.utils.validators import Validators
except ModuleNotFoundError:
    from utils.validators import Validators

logger = logging.getLogger(__name__)

class Rule:
    """Represents categorization rules"""
    
    def __init__(
        self,
        pattern: str,
        category: str,
        rule_type: str = "extension",
        filename_contains: str = "",
        extension: str = "",
        priority: int = 0,
        order_index: int = 0,
    ) -> None:
        """Initialize a Rule with a pattern, category, and type."""
        
        self.pattern = pattern.lower()
        self.category = category
        self.rule_type = rule_type
        self.filename_contains = filename_contains
        self.extension = extension.lower()
        self.priority = priority
        self.order_index = order_index
        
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
        elif self.rule_type == "custom":
            name_only = Path(filename).stem
            extension_only = Path(filename).suffix.lower().strip('.')

            filename_match = True if not self.filename_contains else self.filename_contains in name_only
            extension_match = True if not self.extension else self.extension == extension_only
            return filename_match and extension_match
        elif self.rule_type == "regex":
            if self.compiled_pattern is None:
                return False
            return bool(self.compiled_pattern.search(filename))
        return False

class RuleEngine:
    """Categorizes files based on predefined and custom rules."""
    
    def __init__(
        self,
        default_categories: Optional[Dict[str, List[str]]] = None,
        custom_rules: Optional[List[Dict[str, Any]]] = None,
    ):
        """Initialize the RuleEngine with default categories."""
        
        self.rules: List[Rule] = []
        self.default_rules: List[Rule] = []
        self.custom_rules: List[Rule] = []
        self.categories = set()
        self._default_order_counter = 0
        
        if default_categories:
            for category, extensions in default_categories.items():
                for ext in extensions:
                    self.add_extension_rule(ext, category, rebuild=False)

        self.load_custom_rules(custom_rules or [])
        self._rebuild_rules()
    
    def add_extension_rule(self, extension: str, category: str, rebuild: bool = True) -> bool:
        """Add extension based rule."""
        
        try:
            normalized_extension = Validators.normalize_extension(extension)

            valid_extension, extension_error = Validators.validate_extension(normalized_extension)
            if not valid_extension:
                logger.error(f"Rejected extension rule '{extension}': {extension_error}")
                return False

            valid_category, category_error = Validators.validate_category_name(category)
            if not valid_category:
                logger.error(f"Rejected category '{category}': {category_error}")
                return False

            new_rule = Rule(
                pattern=normalized_extension,
                category=category,
                rule_type="extension",
                priority=0,
                order_index=self._default_order_counter,
            )
            self._default_order_counter += 1
            self.default_rules.append(new_rule)
            self.categories.add(category)

            if rebuild:
                self._rebuild_rules()

            logger.info(f"Added extension rule: {normalized_extension} -> {category}")
            return True
        except Exception as e:
            logger.error(f"Error adding extension rule: {e}")
            return False

    def load_custom_rules(self, rules_data: List[Dict[str, Any]]) -> None:
        """Load and prioritize custom rules from config."""
        self.custom_rules = []

        valid, message, normalized_rules = Validators.validate_custom_rules(rules_data)
        if not valid:
            logger.error(f"Custom rules rejected: {message}")
            self._rebuild_rules()
            return

        for index, rule_data in enumerate(normalized_rules):
            filename_contains = rule_data["filename_contains"]
            extension = rule_data["extension"]
            target_directory = rule_data["target_directory"]

            if filename_contains and extension:
                priority = 300
            elif filename_contains:
                priority = 200
            else:
                priority = 100

            self.custom_rules.append(
                Rule(
                    pattern="",
                    category=target_directory,
                    rule_type="custom",
                    filename_contains=filename_contains,
                    extension=extension,
                    priority=priority,
                    order_index=index,
                )
            )
            self.categories.add(target_directory)

        self._rebuild_rules()

    def reload(self, default_categories: Dict[str, List[str]], custom_rules: List[Dict[str, Any]]) -> None:
        """Reload default and custom rules from latest configuration."""
        self.rules = []
        self.default_rules = []
        self.custom_rules = []
        self.categories = set()
        self._default_order_counter = 0

        for category, extensions in default_categories.items():
            for ext in extensions:
                self.add_extension_rule(ext, category, rebuild=False)

        self.load_custom_rules(custom_rules)

    def _rebuild_rules(self) -> None:
        """Build the runtime rules list with deterministic precedence."""
        combined_rules = self.custom_rules + self.default_rules
        self.rules = sorted(combined_rules, key=lambda rule: (-rule.priority, rule.order_index))
    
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