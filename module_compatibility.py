"""
Module compatibility checker for Odoo 13 to 18 migration
"""
import logging
from typing import Dict, List, Tuple
from database_handler import DatabaseHandler

logger = logging.getLogger(__name__)

# Modules that were removed or merged in Odoo 18
REMOVED_MODULES = {
    'web_settings_dashboard': 'Merged into web module',
    'web_diagram': 'Removed - use web_diagram_iot',
    'web_tour': 'Merged into web module',
    'web_unsupported': 'Removed - no longer needed',
    'board': 'Merged into web module',
    'calendar_sms': 'Merged into calendar',
    'hr_org_chart': 'Merged into hr',
    'web_clearbit': 'Removed',
    'web_settings': 'Merged into web module',
}

# Modules renamed in Odoo 18
RENAMED_MODULES = {
    'web_settings_dashboard': 'web',
    'web_diagram': 'web_diagram_iot',
    'hr_org_chart': 'hr',
    'calendar_sms': 'calendar',
}

# Core modules that must exist
CORE_MODULES = [
    'base',
    'web',
    'sale',
    'purchase',
    'account',
    'stock',
    'hr',
    'crm',
    'project',
]

# API changes mapping by version
API_CHANGES = {
    '13.0_to_14.0': {
        'removed_decorators': ['@api.multi', '@api.one', '@api.returns'],
        'changes': [
            {
                'name': 'fields.Float digits',
                'old': 'fields.Float(digits=(16, 2))',
                'new': 'fields.Float(digits="Account")',
            },
            {
                'name': 'Python 2 compatibility',
                'old': 'unicode(), basestring, xrange()',
                'new': 'str(), str, range()',
            },
        ]
    },
    '14.0_to_15.0': {
        'changes': [
            {
                'name': 'account.invoice merged',
                'old': 'account.invoice model',
                'new': 'account.move with move_type field',
            },
            {
                'name': 'fields.Date.context_today()',
                'old': 'fields.Date.context_today(self)',
                'new': 'fields.Date.context_today(self, context=self.env.context)',
            },
        ]
    },
    '15.0_to_16.0': {
        'changes': [
            {
                'name': 'jQuery removal',
                'old': 'jQuery in web.assets_common',
                'new': 'Native JS or OWL framework',
            },
            {
                'name': 'Asset structure',
                'old': 'web.assets_common',
                'new': 'web.assets_backend, web.assets_frontend',
            },
        ]
    },
    '16.0_to_17.0': {
        'changes': [
            {
                'name': 'OWL framework',
                'old': 'OWL v1 (Widget-based)',
                'new': 'OWL v2 (Component-based)',
            },
            {
                'name': 'View inheritance groups',
                'old': 'groups attribute in xpath',
                'new': 'groups_id in record',
            },
        ]
    },
    '17.0_to_18.0': {
        'changes': [
            {
                'name': 'fields.Properties',
                'old': 'Custom JSON fields',
                'new': 'fields.Properties for dynamic attributes',
            },
            {
                'name': 'Command pattern',
                'old': 'Direct x2many assignment',
                'new': 'Command.create(), Command.update(), Command.delete()',
            },
        ]
    },
}

# XML view changes
XML_CHANGES = {
    'form_view': {
        'old_attrs': ['string', 'model', 'type'],
        'new_attrs': ['string', 'model', 'type'],
        'changes': 'Check for deprecated field widgets'
    },
    'tree_view': {
        'changes': 'Check for deprecated attributes'
    },
    'search_view': {
        'changes': 'Check for deprecated filter syntax'
    },
}


class ModuleCompatibilityChecker:
    """Check module compatibility for migration"""

    def __init__(self, source_db: DatabaseHandler, target_db: DatabaseHandler):
        self.source_db = source_db
        self.target_db = target_db
        self.compatibility_report = {}

    def check_all_modules(self) -> Dict[str, any]:
        """Check compatibility of all installed modules"""
        logger.info("Starting module compatibility check...")

        installed_modules = self.source_db.get_installed_modules()
        report = {
            'total_modules': len(installed_modules),
            'compatible': [],
            'removed': [],
            'renamed': [],
            'requires_update': [],
            'custom_modules': [],
            'issues': []
        }

        for module in installed_modules:
            status = self.check_module(module)
            category = status['category']

            if category == 'compatible':
                report['compatible'].append(module)
            elif category == 'removed':
                report['removed'].append({
                    'name': module,
                    'reason': REMOVED_MODULES.get(module, 'Unknown')
                })
            elif category == 'renamed':
                report['renamed'].append({
                    'old_name': module,
                    'new_name': RENAMED_MODULES.get(module)
                })
            elif category == 'requires_update':
                report['requires_update'].append({
                    'name': module,
                    'issues': status.get('issues', [])
                })
            elif category == 'custom':
                report['custom_modules'].append(module)

            if status.get('issues'):
                report['issues'].extend(status['issues'])

        self.compatibility_report = report
        return report

    def check_module(self, module_name: str) -> Dict[str, any]:
        """Check individual module compatibility"""
        status = {
            'name': module_name,
            'category': 'compatible',
            'issues': []
        }

        # Check if module is removed
        if module_name in REMOVED_MODULES:
            status['category'] = 'removed'
            status['reason'] = REMOVED_MODULES[module_name]
            return status

        # Check if module is renamed
        if module_name in RENAMED_MODULES:
            status['category'] = 'renamed'
            status['new_name'] = RENAMED_MODULES[module_name]
            return status

        # Check if it's a custom module
        if not self._is_core_module(module_name):
            status['category'] = 'custom'
            status['issues'].append('Custom module - requires manual review')
            return status

        # Check for known compatibility issues
        issues = self._check_known_issues(module_name)
        if issues:
            status['category'] = 'requires_update'
            status['issues'] = issues

        return status

    def _is_core_module(self, module_name: str) -> bool:
        """Check if module is a core Odoo module"""
        core_prefixes = ['base', 'web', 'sale', 'purchase', 'account', 'stock',
                         'hr', 'crm', 'project', 'mail', 'calendar', 'survey']
        return any(module_name.startswith(prefix) for prefix in core_prefixes)

    def _check_known_issues(self, module_name: str) -> List[str]:
        """Check for known compatibility issues"""
        issues = []

        # Check for specific module issues
        if module_name == 'account':
            issues.append('Account module: Check for tax calculation changes')
            issues.append('Account module: Verify journal entries migration')

        if module_name == 'sale':
            issues.append('Sale module: Check for order workflow changes')
            issues.append('Sale module: Verify pricing rules migration')

        if module_name == 'stock':
            issues.append('Stock module: Check for warehouse configuration')
            issues.append('Stock module: Verify inventory valuation method')

        if module_name == 'hr':
            issues.append('HR module: Check for employee data structure changes')

        return issues

    def check_dependencies(self, module_name: str) -> Dict[str, any]:
        """Check module dependencies compatibility"""
        dependencies = self.source_db.get_module_dependencies(module_name)

        result = {
            'module': module_name,
            'dependencies': dependencies,
            'missing_dependencies': [],
            'incompatible_dependencies': []
        }

        for dep in dependencies:
            if dep in REMOVED_MODULES:
                result['incompatible_dependencies'].append({
                    'name': dep,
                    'reason': REMOVED_MODULES[dep]
                })

        return result

    def generate_report(self) -> str:
        """Generate compatibility report"""
        report = self.compatibility_report
        lines = []

        lines.append("=" * 70)
        lines.append("ODOO 13 TO 18 MODULE COMPATIBILITY REPORT")
        lines.append("=" * 70)
        lines.append("")

        lines.append(f"Total Modules: {report['total_modules']}")
        lines.append(f"Compatible: {len(report['compatible'])}")
        lines.append(f"Removed: {len(report['removed'])}")
        lines.append(f"Renamed: {len(report['renamed'])}")
        lines.append(f"Requires Update: {len(report['requires_update'])}")
        lines.append(f"Custom Modules: {len(report['custom_modules'])}")
        lines.append("")

        if report['removed']:
            lines.append("REMOVED MODULES:")
            for item in report['removed']:
                lines.append(f"  - {item['name']}: {item['reason']}")
            lines.append("")

        if report['renamed']:
            lines.append("RENAMED MODULES:")
            for item in report['renamed']:
                lines.append(f"  - {item['old_name']} → {item['new_name']}")
            lines.append("")

        if report['requires_update']:
            lines.append("MODULES REQUIRING UPDATES:")
            for item in report['requires_update']:
                lines.append(f"  - {item['name']}")
                for issue in item['issues']:
                    lines.append(f"    • {issue}")
            lines.append("")

        if report['custom_modules']:
            lines.append("CUSTOM MODULES (Manual Review Required):")
            for module in report['custom_modules']:
                lines.append(f"  - {module}")
            lines.append("")

        if report['issues']:
            lines.append("ISSUES FOUND:")
            for issue in report['issues']:
                lines.append(f"  • {issue}")
            lines.append("")

        return "\n".join(lines)
