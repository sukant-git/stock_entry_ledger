frappe.query_reports["Stock Ledger Report"] = {
    filters: [
        {
            fieldname: "item",
            label: "Item",
            fieldtype: "Link",
            options: "Item_SEL",
            
        },
        {
            fieldname: "ware_house_location",
            label: "Warehouse",
            fieldtype: "Link",
            options: "Ware House_SEL",
        
        },
        {
            fieldname: "from_date",
            label: "From Date",
            fieldtype: "Date",
            reqd: 1
        },
        {
            fieldname: "to_date",
            label: "To Date",
            fieldtype: "Date",
            reqd: 1
        }
    ],

    
};
