"""
Code migration utilities for Odoo 13 to 18
"""
import logging
import re
import os
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import xml.etree.ElementTree as ET

logger = logging.getLogger(__name__)

# Python API changes mapping
PYTHON_CHANGES = {
    # Decorator changes
    r'@api\.multi': '@api.model',  # Deprecated in v13+
    r'@api\.one': '@api.model',    # Deprecated in v13+

    # Field changes
    r'fields\.Float\(digits=\(16,\s*2\)\)': 'fields.Float(digits="Account")',
    r'fields\.Monetary': 'fields.Monetary',

    # Model changes
    r'_track\s*=\s*\{': '_track_visibility = "onchange"\n    _track = {',

    # API method changes
    r'\.search\(\[\]\)': '.search([])',
    r'\.create\(': '.create(',
    r'\.write\(': '.write(',
    r'\.unlink\(': '.unlink(',
}

# XML view changes
XML_DEPRECATED_ATTRS = {
    'form': ['editable', 'create', 'edit', 'delete'],
    'tree': ['editable', 'create', 'edit', 'delete'],
    'search': ['string'],
}

# Removed methods/attributes
REMOVED_METHODS = {
    'ensure_one': 'Check if record exists before operations',
    'mapped': 'Use list comprehension or mapped()',
    'filtered': 'Use list comprehension or filtered()',
    'sorted': 'Use sorted() or sorted_by()',
}


class CodeMigrator:
    """Handles code migration from Odoo 13 to 18"""

    def __init__(self, source_path: str):
        self.source_path = source_path
        self.migration_report = {
            'files_processed': 0,
            'issues_found': [],
            'warnings': [],
            'suggestions': []
        }

    def migrate_python_file(self, file_path: str) -> Dict[str, any]:
        """Migrate Python file from Odoo 13 to 18"""
        logger.info(f"Migrating Python file: {file_path}")
        issues = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            original_content = content
            migrated_content = content

            # Apply Python API changes
            for old_pattern, new_pattern in PYTHON_CHANGES.items():
                migrated_content = re.sub(old_pattern, new_pattern, migrated_content)

            # Check for deprecated patterns
            issues.extend(self._check_deprecated_patterns(migrated_content))

            # Check for removed methods
            issues.extend(self._check_removed_methods(migrated_content))

            # Check for API changes
            issues.extend(self._check_api_changes(migrated_content))

            return {
                'file': file_path,
                'status': 'migrated' if migrated_content != original_content else 'no_changes',
                'issues': issues,
                'original_content': original_content,
                'migrated_content': migrated_content
            }

        except Exception as e:
            logger.error(f"Failed to migrate {file_path}: {e}")
            return {
                'file': file_path,
                'status': 'error',
                'error': str(e),
                'issues': []
            }

    def migrate_xml_file(self, file_path: str) -> Dict[str, any]:
        """Migrate XML file (views, manifests) from Odoo 13 to 18"""
        logger.info(f"Migrating XML file: {file_path}")
        issues = []

        try:
            tree = ET.parse(file_path)
            root = tree.getroot()

            # Check for deprecated attributes
            issues.extend(self._check_xml_deprecated_attrs(root))

            # Check for deprecated field widgets
            issues.extend(self._check_deprecated_widgets(root))

            # Check for deprecated view attributes
            issues.extend(self._check_view_attributes(root))

            return {
                'file': file_path,
                'status': 'analyzed',
                'issues': issues
            }

        except Exception as e:
            logger.error(f"Failed to migrate {file_path}: {e}")
            return {
                'file': file_path,
                'status': 'error',
                'error': str(e),
                'issues': []
            }

    def migrate_manifest(self, file_path: str) -> Dict[str, any]:
        """Migrate __manifest__.py file"""
        logger.info(f"Migrating manifest: {file_path}")
        issues = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Check for version
            if "'version':" in content or '"version":' in content:
                version_match = re.search(r"['\"]version['\"]\s*:\s*['\"]([^'\"]+)['\"]", content)
                if version_match:
                    old_version = version_match.group(1)
                    if old_version.startswith('13'):
                        issues.append(f"Update version from {old_version} to 18.0.x.x")

            # Check for deprecated dependencies
            if 'web_settings_dashboard' in content:
                issues.append("Remove 'web_settings_dashboard' - merged into web")
            if 'web_tour' in content:
                issues.append("Remove 'web_tour' - merged into web")

            # Check for installable flag
            if "'installable':" not in content and '"installable":' not in content:
                issues.append("Add 'installable': True to manifest")

            # Check for license (mandatory best-practice in newer versions)
            if "'license':" not in content and '"license":' not in content:
                issues.append("Add 'license': 'LGPL-3' (or appropriate) to manifest")

            # Check for application flag
            if "'application':" not in content and '"application":' not in content:
                issues.append("Consider adding 'application': True/False as appropriate")

            # Assets dictionary check (V16+)
            has_assets_dict = re.search(r"['\"]assets['\"]\s*:\s*\{", content) is not None
            has_static = False
            module_root = Path(file_path).parent
            # Detect static files existence nearby
            for candidate in ['static/src/js', 'static/src/css', 'static/js', 'static/css']:
                if (module_root / candidate).exists():
                    has_static = True
                    break
            if has_static and not has_assets_dict:
                issues.append("Define 'assets' in manifest for JS/CSS instead of XML inheritance of web.assets_*")

            return {
                'file': file_path,
                'status': 'analyzed',
                'issues': issues
            }

        except Exception as e:
            logger.error(f"Failed to migrate manifest {file_path}: {e}")
            return {
                'file': file_path,
                'status': 'error',
                'error': str(e),
                'issues': []
            }

    def _check_deprecated_patterns(self, content: str) -> List[str]:
        """Check for deprecated patterns"""
        issues = []

        patterns = {
            r'@api\.multi': 'Decorator @api.multi is deprecated',
            r'@api\.one': 'Decorator @api.one is deprecated',
            r'@api\.returns\(': 'Decorator @api.returns is deprecated',
            r'\.ensure_one\(\)': 'Method ensure_one() should be reviewed',
            r'_track\s*=': 'Check _track definition for compatibility',
        }

        for pattern, message in patterns.items():
            if re.search(pattern, content):
                issues.append(message)

        return issues

    def _check_removed_methods(self, content: str) -> List[str]:
        """Check for removed methods"""
        issues = []

        for method, note in REMOVED_METHODS.items():
            if method in content:
                issues.append(f"Method '{method}' found - {note}")

        return issues

    def _check_api_changes(self, content: str) -> List[str]:
        """Check for API changes"""
        issues = []

        if 'fields.Float' in content and 'digits=' in content:
            issues.append("Review Float field digits parameter - may need update")

        if 'datetime.now()' in content:
            issues.append("Consider using fields.Datetime.now() for timezone awareness")

        if 'fields.Selection' in content:
            issues.append("Review Selection field - check for selection_add usage in Odoo 18")

        # context_today signature changes (14->15)
        if re.search(r'fields\.(Date|Datetime)\.context_today\(', content):
            issues.append("Review fields.Date/Datetime.context_today signature for V15+")

        # x2many command pattern
        if re.search(r"write\(\{.*\b_ids\b\s*:\s*\[(\(|\()", content):
            issues.append("Use Command.create/update/delete for x2many operations in V17+")

        # fields.Properties (V18)
        if 'fields.Properties' in content:
            issues.append("Verify fields.Properties usage and schema for V18")

        return issues

    def _check_xml_deprecated_attrs(self, root: ET.Element) -> List[str]:
        """Check for deprecated XML attributes"""
        issues = []

        for elem in root.iter():
            tag = elem.tag
            if tag in XML_DEPRECATED_ATTRS:
                for attr in XML_DEPRECATED_ATTRS[tag]:
                    if attr in elem.attrib:
                        issues.append(f"Deprecated attribute '{attr}' in <{tag}> element")

            # attrs dict deprecations -> suggest separate invisible/required
            if 'attrs' in elem.attrib:
                issues.append("Found 'attrs' dict; prefer invisible/required/readonly expr in V16+")

        return issues

    def _check_deprecated_widgets(self, root: ET.Element) -> List[str]:
        """Check for deprecated field widgets"""
        issues = []

        deprecated_widgets = [
            'web_settings_dashboard',
            'web_diagram',
            'kanban_state_selection',
        ]

        for elem in root.iter('field'):
            widget = elem.get('widget', '')
            if widget in deprecated_widgets:
                issues.append(f"Deprecated widget '{widget}' found")

        return issues

    def _check_view_attributes(self, root: ET.Element) -> List[str]:
        """Check for view attribute issues"""
        issues = []

        for elem in root.iter():
            if elem.tag == 'form':
                if 'editable' in elem.attrib:
                    issues.append("Form attribute 'editable' should be reviewed")
            elif elem.tag == 'tree':
                if 'editable' in elem.attrib:
                    issues.append("Tree attribute 'editable' should be reviewed")

        return issues

    def scan_js_file(self, file_path: str) -> Dict[str, any]:
        """Scan JS file for migration issues (OWL/jQuery/assets)"""
        logger.info(f"Scanning JavaScript file: {file_path}")
        issues: List[str] = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # RequireJS legacy modules
            if re.search(r"odoo\.define\(", content):
                issues.append("Legacy odoo.define AMD module detected; migrate to ES module with /** @odoo-module **/")

            # Legacy Widget usage
            if re.search(r"require\(['\"]web\.Widget['\"]\)", content):
                issues.append("Legacy web.Widget detected; migrate to OWL Component and @web/core/registry")

            # jQuery usage
            if re.search(r"\$\(|jQuery\(", content):
                issues.append("jQuery usage detected; remove in V16+ and use native DOM/OWL")

            # Missing @odoo-module header for ES modules
            if 'odoo.define' not in content and 'require(' not in content:
                if '/** @odoo-module **/' not in content:
                    issues.append("Missing /** @odoo-module **/ header in ES module")

            return {
                'file': file_path,
                'status': 'analyzed',
                'issues': issues
            }
        except Exception as e:
            logger.error(f"Failed to scan JS {file_path}: {e}")
            return {
                'file': file_path,
                'status': 'error',
                'error': str(e),
                'issues': []
            }

    def scan_directory(self, directory: str) -> Dict[str, any]:
        """Scan directory for migration issues"""
        logger.info(f"Scanning directory: {directory}")
        results = {
            'python_files': [],
            'xml_files': [],
            'manifest_files': [],
            'js_files': [],
            'total_issues': 0
        }

        path = Path(directory)

        # Scan Python files
        for py_file in path.rglob('*.py'):
            if '__pycache__' not in str(py_file):
                result = self.migrate_python_file(str(py_file))
                results['python_files'].append(result)
                results['total_issues'] += len(result.get('issues', []))

        # Scan XML files
        for xml_file in path.rglob('*.xml'):
            result = self.migrate_xml_file(str(xml_file))
            results['xml_files'].append(result)
            results['total_issues'] += len(result.get('issues', []))

        # Scan manifest files
        for manifest_file in path.rglob('__manifest__.py'):
            result = self.migrate_manifest(str(manifest_file))
            results['manifest_files'].append(result)
            results['total_issues'] += len(result.get('issues', []))

        # Scan JavaScript files
        for js_file in list(path.rglob('static/**/*.js')) + list(path.rglob('**/*.js')):
            # Avoid scanning node_modules or external libs
            p = str(js_file)
            if any(skip in p for skip in ['node_modules', 'lib', 'dist', 'build', '__pycache__']):
                continue
            result = self.scan_js_file(p)
            results['js_files'].append(result)
            results['total_issues'] += len(result.get('issues', []))

        return results

    def generate_migration_report(self, scan_results: Dict) -> str:
        """Generate migration report"""
        lines = []

        lines.append("=" * 70)
        lines.append("CODE MIGRATION REPORT (Odoo 13 → 18)")
        lines.append("=" * 70)
        lines.append("")

        lines.append(f"Python Files Scanned: {len(scan_results['python_files'])}")
        lines.append(f"XML Files Scanned: {len(scan_results['xml_files'])}")
        lines.append(f"Manifest Files Scanned: {len(scan_results['manifest_files'])}")
        lines.append(f"JS Files Scanned: {len(scan_results.get('js_files', []))}")
        lines.append(f"Total Issues Found: {scan_results['total_issues']}")
        lines.append("")

        if scan_results['python_files']:
            lines.append("PYTHON FILES WITH ISSUES:")
            for file_result in scan_results['python_files']:
                if file_result.get('issues'):
                    lines.append(f"  {file_result['file']}")
                    for issue in file_result['issues']:
                        lines.append(f"    - {issue}")
            lines.append("")

        if scan_results['xml_files']:
            lines.append("XML FILES WITH ISSUES:")
            for file_result in scan_results['xml_files']:
                if file_result.get('issues'):
                    lines.append(f"  {file_result['file']}")
                    for issue in file_result['issues']:
                        lines.append(f"    - {issue}")
            lines.append("")

        if scan_results['manifest_files']:
            lines.append("MANIFEST FILES WITH ISSUES:")
            for file_result in scan_results['manifest_files']:
                if file_result.get('issues'):
                    lines.append(f"  {file_result['file']}")
                    for issue in file_result['issues']:
                        lines.append(f"    - {issue}")
            lines.append("")

        if scan_results.get('js_files'):
            lines.append("JS FILES WITH ISSUES:")
            for file_result in scan_results['js_files']:
                if file_result.get('issues'):
                    lines.append(f"  {file_result['file']}")
                    for issue in file_result['issues']:
                        lines.append(f"    - {issue}")
            lines.append("")

        return "\n".join(lines)
