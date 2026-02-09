# import frappe
# from frappe.utils import flt


# def execute(filters=None):
#     filters = filters or {}
#     columns = get_columns()
#     data = []

#     rows = get_stock_entries(filters)
#     running_totals = {}

#     for row in rows:
#         item_code = row.get("item_code")
#         warehouse = row.get("ware_house_location")
#         key = (item_code, warehouse)

#         qty_change = flt(row.get("qty_change"))

#         if key not in running_totals:
#             running_totals[key] = 0

#         qty_before = running_totals[key]
#         qty_after = qty_before + qty_change
#         running_totals[key] = qty_after

#         data.append({
#             "posting_date": row.get("posting_date"),
#             "posting_time": row.get("posting_date_time"),
#             "warehouse": warehouse,
#             "item_code": item_code,
#             "item_name": row.get("item_name"),
#             # "qty_before": qty_before,
#             # "qty_change": qty_change,
#             "qty_after": qty_after,
#             "voucher_type": row.get("voucher_type"),
#             "voucher_no": row.get("voucher_no"),
#         })

#     return columns, data


# def get_columns():
#     return [
#         {"label": "Posting Date", "fieldname": "posting_date", "fieldtype": "Date", "width": 120},
#         {"label": "Posting Time", "fieldname": "posting_time", "fieldtype": "Time", "width": 100},
#         {
#             "label": "Warehouse",
#             "fieldname": "warehouse",
#             "fieldtype": "Link",
#             "options": "Ware House_SEL",  
#             "width": 180,
#         },
#         {
#             "label": "Item",
#             "fieldname": "item_code",
#             "fieldtype": "Link",
#             "options": "Item",
#             "width": 140,
#         },
#         # {"label": "Qty Before", "fieldname": "qty_before", "fieldtype": "Float", "width": 110},
#         # {"label": "Qty Change", "fieldname": "qty_change", "fieldtype": "Float", "width": 110},
#         {"label": "Balance", "fieldname": "qty_after", "fieldtype": "Float", "width": 110},
#         {"label": "Voucher Type", "fieldname": "voucher_type", "width": 120},
#         {"label": "Voucher No", "fieldname": "voucher_no", "width": 180},
#     ]

# def get_stock_entries(filters):
#     condition = "sl.is_cancelled = 0"
#     values = {}

#     if filters.get("item"):
#         condition += " AND sl.item = %(item)s"
#         values["item"] = filters["item"]

#     if filters.get("ware_house_location"):
#         condition += " AND sl.ware_house_location = %(ware_house_location)s"
#         values["ware_house_location"] = filters["ware_house_location"]

#     if filters.get("from_date"):
#         condition += " AND sl.posting_date >= %(from_date)s"
#         values["from_date"] = filters["from_date"]

#     if filters.get("to_date"):
#         condition += " AND sl.posting_date <= %(to_date)s"
#         values["to_date"] = filters["to_date"]

#     return frappe.db.sql(f"""
#         SELECT
#             sl.posting_date,
#             sl.posting_date_time,
#             sl.ware_house_location,
#             sl.voucher_type,
#             sl.voucher_no,
#             sl.qty_change,
#             sl.item AS item_code,
#             i.item_name
#         FROM `tabStock Ledger` sl
#         LEFT JOIN `tabItem` i ON i.name = sl.item
#         WHERE {condition}
#         ORDER BY
#             sl.item,
#             sl.ware_house_location,
#             sl.posting_date,
#             sl.posting_date_time
#     """, values, as_dict=True)


# import frappe
# from frappe.utils import flt, getdate, add_days


# def execute(filters=None):
#     filters = filters or {}

#     validate_filters(filters)

#     columns = get_columns()
#     data = []

#     item = filters["item"]
#     warehouse = filters["ware_house_location"]
#     from_date = getdate(filters["from_date"])
#     to_date = getdate(filters["to_date"])

#     opening_balance = get_opening_balance(item, warehouse, from_date)
#     running_balance = opening_balance

#     data.append({
#         "posting_date": add_days(from_date, -1),
#         "ware_house_location": warehouse,
#         "item_code": item,
#         "item_name": "",
#         "qty_change": 0,
#         "balance": running_balance,
#         "voucher_type": "Opening Balance",
#         "voucher_no": "",
#     })

#     rows = get_stock_ledger_rows(item, warehouse, from_date, to_date)

#     for row in rows:
#         running_balance += flt(row.qty_change)

#         data.append({
#             "posting_date": row.posting_date,
#             "ware_house_location": row.ware_house_location,
#             "item_code": row.item_code,
#             "item_name": row.item_name,
#             "qty_change": row.qty_change,
#             "balance": running_balance,
#             "voucher_type": row.voucher_type,
#             "voucher_no": row.voucher_no,
#         })

#     return columns, data

# def validate_filters(filters):
#     required = ["item", "ware_house_location", "from_date", "to_date"]
#     for field in required:
#         if not filters.get(field):
#             frappe.throw(f"{field.replace('_', ' ').title()} is required")


# def get_columns():
#     return [
#         {
#             "label": "Posting Date",
#             "fieldname": "posting_date",
#             "fieldtype": "Date",
#             "width": 120
#         },
#         {
#             "label": "Ware House Location",
#             "fieldname": "ware_house_location",
#             "fieldtype": "Link",
#             "options": "Ware House_SEL",
#             "width": 180
#         },
#         {
#             "label": "Item",
#             "fieldname": "item_code",
#             "fieldtype": "Link",
#             "options": "Item",
#             "width": 140
#         },
#         {
#             "label": "Item Name",
#             "fieldname": "item_name",
#             "width": 180
#         },
#         {
#             "label": "Qty Change",
#             "fieldname": "qty_change",
#             "fieldtype": "Float",
#             "width": 110
#         },
#         {
#             "label": "Balance",
#             "fieldname": "balance",
#             "fieldtype": "Float",
#             "width": 110
#         },
#         {
#             "label": "Voucher Type",
#             "fieldname": "voucher_type",
#             "width": 120
#         },
#         {
#             "label": "Voucher No",
#             "fieldname": "voucher_no",
#             "width": 180
#         },
#     ]


# def get_opening_balance(item, warehouse, from_date):
#     result = frappe.db.sql("""
#         SELECT IFNULL(SUM(qty_change), 0) AS balance
#         FROM `tabStock Ledger`
#         WHERE item = %s
#           AND ware_house_location = %s
#           AND is_cancelled = 0
#           AND posting_date < %s
#     """, (item, warehouse, from_date), as_dict=True)

#     return flt(result[0].balance) if result else 0


# def get_stock_ledger_rows(item, warehouse, from_date, to_date):
#     return frappe.db.sql("""
#         SELECT
#             sl.posting_date,
#             sl.ware_house_location,
#             sl.item AS item_code,
#             i.item_name,
#             sl.qty_change,
#             sl.voucher_type,
#             sl.voucher_no
#         FROM `tabStock Ledger` sl
#         LEFT JOIN `tabItem` i ON i.name = sl.item
#         WHERE sl.is_cancelled = 0
#           AND sl.item = %s
#           AND sl.ware_house_location = %s
#           AND sl.posting_date BETWEEN %s AND %s
#         ORDER BY sl.posting_date, sl.creation
#     """, (item, warehouse, from_date, to_date), as_dict=True)

import frappe
from frappe.utils import flt, getdate

def validate_filters(filters):
    
    required_filters = ["item", "ware_house_location", "from_date", "to_date"]

    missing = [f for f in required_filters if not filters.get(f)]
    if missing:
        frappe.throw(
            f"Missing required filter(s): {','.join(missing)}",
            title="Filter Validation Error"
        )

    from_date = filters.get("from_date")
    to_date = filters.get("to_date")
    if from_date and to_date and from_date > to_date:
        frappe.throw("From Date cannot be later than To Date", title="Filter Validation Error")



def execute(filters=None):
    
    filters = filters or {}
    validate_filters(filters)

    item = filters["item"]
    warehouse = filters["ware_house_location"]
    from_date = getdate(filters["from_date"])
    to_date = getdate(filters["to_date"])

    columns = get_columns()

    running_balance = get_opening_balance(item, warehouse, from_date)

    rows = get_stock_ledger_rows(item, warehouse, from_date, to_date)

    last_row = None

    for row in rows:
        running_balance += flt(row.qty_change)
        last_row = row  
    if not last_row:
        return columns, []

    data = [{
        "item_code": last_row.item_code,
        "warehouse":last_row.ware_house_location,
        "last_qty_change": last_row.qty_change,
        "final_balance": running_balance
    }]

    return columns, data

def get_columns():
    return [
        {
            "label": "Item",
            "fieldname": "item_code",
            "fieldtype": "Link",
            "options": "Item_SEL",
            "width": 200
        },
       
      {
            "label": "Warehouse",
            "fieldname": "warehouse",   
            "width": 220
        },
        {
            "label": "Last Qty Change",
            "fieldname": "last_qty_change",
            "fieldtype": "Float",
            "width": 160
        },
        {
            "label": "Final Balance",
            "fieldname": "final_balance",
            "fieldtype": "Float",
            "width": 160
        }
    ]
def get_opening_balance(item, warehouse, from_date):
    result = frappe.db.sql("""
        SELECT IFNULL(SUM(qty_change), 0) AS balance
        FROM `tabStock Ledger`
        WHERE item = %s
          AND ware_house_location = %s
          AND is_cancelled = 0
          AND posting_date < %s
    """, (item, warehouse, from_date), as_dict=True)

    return flt(result[0].balance)

def get_stock_ledger_rows(item, warehouse, from_date, to_date):
    return frappe.db.sql("""
        SELECT
            sl.posting_date,
            sl.ware_house_location,
            sl.item AS item_code,
            i.item_name,
            sl.qty_change
        FROM `tabStock Ledger` sl
        LEFT JOIN `tabItem` i ON i.name = sl.item
        WHERE sl.is_cancelled = 0
          AND sl.item = %s
          AND sl.ware_house_location = %s
          AND sl.posting_date BETWEEN %s AND %s
        ORDER BY sl.posting_date, sl.creation
    """, (item, warehouse, from_date, to_date), as_dict=True)
