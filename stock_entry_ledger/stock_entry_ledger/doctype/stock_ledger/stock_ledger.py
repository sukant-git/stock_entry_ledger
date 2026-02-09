import frappe
from frappe.model.document import Document

class StockLedger(Document):

    def validate(self):
        self.check_stock(update_future=True)


    def check_stock(self, update_future=False):
        if self.qty_change is None:
            frappe.throw("Qty Change is required")

        item = self.item
        warehouse = self.ware_house_location
        qty_change = self.qty_change
        entry_time = self.posting_date_time


        prev = frappe.db.sql("""
            SELECT qty_after
            FROM `tabStock Ledger`
            WHERE item = %s
              AND ware_house_location = %s
              AND posting_date_time < %s
              AND is_cancelled = 0
            ORDER BY posting_date_time DESC
            LIMIT 1
        """, (item, warehouse, entry_time), as_dict=True)

        qty_before = prev[0].qty_after if prev else 0
        qty_after = qty_before + qty_change

        if qty_after < 0:
            frappe.throw(
                f"❌ Cannot proceed. Stock goes negative for item {item} in {warehouse}"
            )


        self.qty_before = qty_before
        self.qty_after = qty_after


        future = frappe.db.sql("""
            SELECT name, posting_date_time, qty_change, qty_before, qty_after
            FROM `tabStock Ledger`
            WHERE item = %s
              AND ware_house_location = %s
              AND posting_date_time > %s
              AND is_cancelled = 0
            ORDER BY posting_date_time DESC
        """, (item, warehouse, entry_time), as_dict=True)


        running_qty = qty_after
        future_updates = []

        for f in future:
            
            new_qty_before = running_qty
            new_qty_after = new_qty_before + f['qty_change']
            running_qty = new_qty_after


            future_updates.append({
                'name': f['name'],
                'new_qty_before': new_qty_before,
                'new_qty_after': new_qty_after
            })


            if new_qty_after < 0:
                frappe.throw(
                    f"❌ Cannot proceed. Stock goes negative after "
                    f"{f['posting_date_time']} for item {item} in {warehouse}"
                )


        if update_future:
            for u in future_updates:
                frappe.db.sql("""
                    UPDATE `tabStock Ledger`
                    SET qty_before=%s, qty_after=%s
                    WHERE name=%s
                """, (u['new_qty_before'], u['new_qty_after'], u['name']))

        # frappe.msgprint(
        #     f"✅ Stock validated successfully.<br>"
        #     f"Item: <b>{item}</b><br>"
        #     f"Warehouse: <b>{warehouse}</b><br>"
        #     f"Qty Before: <b>{qty_before}</b><br>"
        #     f"Qty Change: <b>{qty_change}</b><br>"
        #     f"Qty After: <b>{qty_after}</b>"
        # )

  