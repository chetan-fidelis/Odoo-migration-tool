"""
Data migration from Odoo 13 to 18
"""
import logging
from typing import Dict, List, Any, Optional
from database_handler import DatabaseHandler
from datetime import datetime

logger = logging.getLogger(__name__)


class DataMigrator:
    """Handles data migration between Odoo versions"""

    def __init__(self, source_db: DatabaseHandler, target_db: DatabaseHandler):
        self.source_db = source_db
        self.target_db = target_db
        self.migration_stats = {}

    def migrate_users(self) -> Dict[str, Any]:
        """Migrate user data"""
        logger.info("Starting user migration...")
        stats = {'total': 0, 'migrated': 0, 'failed': 0}

        try:
            # Get users from source
            query = """
                SELECT id, login, password, name, email, active, create_date, write_date
                FROM res_users WHERE id != 1 ORDER BY id
            """
            users = self.source_db.execute_query(query)
            stats['total'] = len(users)

            for user in users:
                try:
                    insert_query = """
                        INSERT INTO res_users 
                        (login, password, name, email, active, create_date, write_date, create_uid, write_uid)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (login) DO NOTHING
                    """
                    self.target_db.execute_update(insert_query, (
                        user['login'], user['password'], user['name'], user['email'],
                        user['active'], user['create_date'], user['write_date'], 1, 1
                    ))
                    stats['migrated'] += 1
                except Exception as e:
                    logger.warning(f"Failed to migrate user {user['login']}: {e}")
                    stats['failed'] += 1

            logger.info(f"User migration completed: {stats['migrated']}/{stats['total']}")
            return stats

        except Exception as e:
            logger.error(f"User migration failed: {e}")
            return stats

    def migrate_partners(self) -> Dict[str, Any]:
        """Migrate partner/customer data"""
        logger.info("Starting partner migration...")
        stats = {'total': 0, 'migrated': 0, 'failed': 0}

        try:
            query = """
                SELECT id, name, email, phone, mobile, street, city, state_id, 
                       zip, country_id, active, customer, supplier, create_date, write_date
                FROM res_partner WHERE id > 1 ORDER BY id
            """
            partners = self.source_db.execute_query(query)
            stats['total'] = len(partners)

            for partner in partners:
                try:
                    insert_query = """
                        INSERT INTO res_partner 
                        (name, email, phone, mobile, street, city, state_id, zip, country_id,
                         active, customer, supplier, create_date, write_date, create_uid, write_uid)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    self.target_db.execute_update(insert_query, (
                        partner['name'], partner['email'], partner['phone'], partner['mobile'],
                        partner['street'], partner['city'], partner['state_id'], partner['zip'],
                        partner['country_id'], partner['active'], partner['customer'],
                        partner['supplier'], partner['create_date'], partner['write_date'], 1, 1
                    ))
                    stats['migrated'] += 1
                except Exception as e:
                    logger.warning(f"Failed to migrate partner {partner['name']}: {e}")
                    stats['failed'] += 1

            logger.info(f"Partner migration completed: {stats['migrated']}/{stats['total']}")
            return stats

        except Exception as e:
            logger.error(f"Partner migration failed: {e}")
            return stats

    def migrate_products(self) -> Dict[str, Any]:
        """Migrate product data"""
        logger.info("Starting product migration...")
        stats = {'total': 0, 'migrated': 0, 'failed': 0}

        try:
            query = """
                SELECT id, name, default_code, barcode, list_price, standard_price,
                       categ_id, type, active, create_date, write_date
                FROM product_product ORDER BY id
            """
            products = self.source_db.execute_query(query)
            stats['total'] = len(products)

            for product in products:
                try:
                    insert_query = """
                        INSERT INTO product_product 
                        (name, default_code, barcode, list_price, standard_price,
                         categ_id, type, active, create_date, write_date, create_uid, write_uid)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    self.target_db.execute_update(insert_query, (
                        product['name'], product['default_code'], product['barcode'],
                        product['list_price'], product['standard_price'], product['categ_id'],
                        product['type'], product['active'], product['create_date'],
                        product['write_date'], 1, 1
                    ))
                    stats['migrated'] += 1
                except Exception as e:
                    logger.warning(f"Failed to migrate product {product['name']}: {e}")
                    stats['failed'] += 1

            logger.info(f"Product migration completed: {stats['migrated']}/{stats['total']}")
            return stats

        except Exception as e:
            logger.error(f"Product migration failed: {e}")
            return stats

    def migrate_sales_orders(self) -> Dict[str, Any]:
        """Migrate sales orders"""
        logger.info("Starting sales order migration...")
        stats = {'total': 0, 'migrated': 0, 'failed': 0}

        try:
            query = """
                SELECT id, name, partner_id, date_order, amount_total, state,
                       create_date, write_date
                FROM sale_order ORDER BY id
            """
            orders = self.source_db.execute_query(query)
            stats['total'] = len(orders)

            for order in orders:
                try:
                    insert_query = """
                        INSERT INTO sale_order 
                        (name, partner_id, date_order, amount_total, state,
                         create_date, write_date, create_uid, write_uid)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    self.target_db.execute_update(insert_query, (
                        order['name'], order['partner_id'], order['date_order'],
                        order['amount_total'], order['state'], order['create_date'],
                        order['write_date'], 1, 1
                    ))
                    stats['migrated'] += 1
                except Exception as e:
                    logger.warning(f"Failed to migrate order {order['name']}: {e}")
                    stats['failed'] += 1

            logger.info(f"Sales order migration completed: {stats['migrated']}/{stats['total']}")
            return stats

        except Exception as e:
            logger.error(f"Sales order migration failed: {e}")
            return stats

    def migrate_purchase_orders(self) -> Dict[str, Any]:
        """Migrate purchase orders"""
        logger.info("Starting purchase order migration...")
        stats = {'total': 0, 'migrated': 0, 'failed': 0}

        try:
            query = """
                SELECT id, name, partner_id, date_order, amount_total, state,
                       create_date, write_date
                FROM purchase_order ORDER BY id
            """
            orders = self.source_db.execute_query(query)
            stats['total'] = len(orders)

            for order in orders:
                try:
                    insert_query = """
                        INSERT INTO purchase_order 
                        (name, partner_id, date_order, amount_total, state,
                         create_date, write_date, create_uid, write_uid)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    self.target_db.execute_update(insert_query, (
                        order['name'], order['partner_id'], order['date_order'],
                        order['amount_total'], order['state'], order['create_date'],
                        order['write_date'], 1, 1
                    ))
                    stats['migrated'] += 1
                except Exception as e:
                    logger.warning(f"Failed to migrate PO {order['name']}: {e}")
                    stats['failed'] += 1

            logger.info(f"Purchase order migration completed: {stats['migrated']}/{stats['total']}")
            return stats

        except Exception as e:
            logger.error(f"Purchase order migration failed: {e}")
            return stats

    def migrate_accounting_entries(self) -> Dict[str, Any]:
        """Migrate accounting journal entries"""
        logger.info("Starting accounting entry migration...")
        stats = {'total': 0, 'migrated': 0, 'failed': 0}

        try:
            query = """
                SELECT id, name, date, journal_id, state, amount, create_date, write_date
                FROM account_move ORDER BY id
            """
            entries = self.source_db.execute_query(query)
            stats['total'] = len(entries)

            for entry in entries:
                try:
                    insert_query = """
                        INSERT INTO account_move 
                        (name, date, journal_id, state, amount, create_date, write_date, create_uid, write_uid)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """
                    self.target_db.execute_update(insert_query, (
                        entry['name'], entry['date'], entry['journal_id'], entry['state'],
                        entry['amount'], entry['create_date'], entry['write_date'], 1, 1
                    ))
                    stats['migrated'] += 1
                except Exception as e:
                    logger.warning(f"Failed to migrate entry {entry['name']}: {e}")
                    stats['failed'] += 1

            logger.info(f"Accounting entry migration completed: {stats['migrated']}/{stats['total']}")
            return stats

        except Exception as e:
            logger.error(f"Accounting entry migration failed: {e}")
            return stats

    def migrate_inventory(self) -> Dict[str, Any]:
        """Migrate inventory data"""
        logger.info("Starting inventory migration...")
        stats = {'total': 0, 'migrated': 0, 'failed': 0}

        try:
            query = """
                SELECT id, product_id, location_id, quantity, create_date, write_date
                FROM stock_quant ORDER BY id
            """
            quants = self.source_db.execute_query(query)
            stats['total'] = len(quants)

            for quant in quants:
                try:
                    insert_query = """
                        INSERT INTO stock_quant 
                        (product_id, location_id, quantity, create_date, write_date, create_uid, write_uid)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """
                    self.target_db.execute_update(insert_query, (
                        quant['product_id'], quant['location_id'], quant['quantity'],
                        quant['create_date'], quant['write_date'], 1, 1
                    ))
                    stats['migrated'] += 1
                except Exception as e:
                    logger.warning(f"Failed to migrate inventory: {e}")
                    stats['failed'] += 1

            logger.info(f"Inventory migration completed: {stats['migrated']}/{stats['total']}")
            return stats

        except Exception as e:
            logger.error(f"Inventory migration failed: {e}")
            return stats

    def get_migration_summary(self) -> Dict[str, Any]:
        """Get summary of all migrations"""
        return self.migration_stats
