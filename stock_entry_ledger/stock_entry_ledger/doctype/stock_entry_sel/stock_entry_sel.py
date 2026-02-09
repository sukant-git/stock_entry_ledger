import frappe
from frappe.model.document import Document

class StockEntry_SEL(Document):

    def validate(self):
        self.validate_transaction_type()
        self.validate_locations()
        self.validate_items()


    def validate_transaction_type(self):
        allowed = ("Material consumed", "Material receipt", "Send to warehouse")
        if self.type_of_transaction not in allowed:
            frappe.throw("Invalid Type of Transaction")

    def validate_locations(self):
        if self.type_of_transaction == "Material consumed" and not self.from_warehouse:
            frappe.throw("From Warehouse required")

        if self.type_of_transaction == "Material receipt" and not self.to_warehouse:
            frappe.throw("To Warehouse required")

        if self.type_of_transaction == "Send to warehouse":
            if not self.from_warehouse or not self.to_warehouse:
                frappe.throw("Both warehouses required")
            if self.from_warehouse == self.to_warehouse:
                frappe.throw("Warehouses cannot be same")

    def validate_items(self):
        if not self.child:
            frappe.throw("Add at least one item")

        for row in self.child:
            if not row.item_code or row.quantity <= 0:
                frappe.throw("Invalid item or quantity")

    
    def on_submit(self):
        for row in self.child:
            self.create_stock_ledger(row)

        for row in self.child:
            self.update_stock_balance_from_ledger(row)


    def create_stock_ledger(self, row):
        movements = []

        if self.type_of_transaction in ("Material consumed", "Send to warehouse"):
            movements.append((self.from_warehouse, -row.quantity))

        if self.type_of_transaction in ("Material receipt", "Send to warehouse"):
            movements.append((self.to_warehouse, row.quantity))

        for location, qty_change in movements:
            frappe.get_doc({
                "doctype": "Stock Ledger",
                "item": row.item,
                "ware_house_location": location,
                "qty_change": qty_change,
                "voucher_type": "Stock Entry_SEL",
                "voucher_no": self.name,
                "posting_date": self.posting_date,
                "posting_date_time": self.posting_date_time,
                "is_cancelled": 0
            }).insert(ignore_permissions=True)


    def update_stock_balance_from_ledger(self, row):
        locations = []

        if self.type_of_transaction in ("Material consumed", "Send to warehouse"):
            locations.append(self.from_warehouse)

        if self.type_of_transaction in ("Material receipt", "Send to warehouse"):
            locations.append(self.to_warehouse)

        for location in locations:
            latest_qty = frappe.db.sql("""
                SELECT qty_after
                FROM `tabStock Ledger`
                WHERE item=%s
                  AND ware_house_location=%s
                  AND is_cancelled = 0
                ORDER BY posting_date_time DESC
                LIMIT 1
            """, (row.item, location), as_dict=True)

            current_qty = latest_qty[0].qty_after if latest_qty else 0

            balance = frappe.db.get_value(
                "Stock Balance_SEL",
                {"item_code": row.item_code, "location": location},
                "name"
            )

            if balance:
                frappe.db.sql("""
                    UPDATE `tabStock Balance_SEL`
                    SET current_quantity=%s
                    WHERE name=%s
                """, (current_qty, balance))
            else:
                frappe.get_doc({
                    "doctype": "Stock Balance_SEL",
                    "item_code": row.item_code,
                    "item_name": row.item,
                    "location": location,
                    "current_quantity": current_qty,
                    "posting_date": self.posting_date
                }).insert(ignore_permissions=True)
