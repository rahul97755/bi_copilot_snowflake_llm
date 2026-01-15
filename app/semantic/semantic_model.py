SEMANTIC_MODEL = {

    "metrics": {
        "customer_count": {
            "column": "l.customer_id",
            "aggregation": "COUNT_DISTINCT",
            "description": "Unique customers"
        },
        "avg_dpd": {
            "column": "p.days_past_due",
            "aggregation": "AVG",
            "description": "Average DPD"
        },
        "avg_age": {
            "column": "l.age",
            "aggregation": "AVG",
            "description": "Average age"
        },
        # ---------- LOAN / DISBURSEMENT ----------
        "total_disbursement": {
            "column": "l.amount",
            "aggregation": "SUM",
            "description": "Total loan amount disbursed"
        },

        "avg_disbursement": {
            "column": "l.amount",
            "aggregation": "AVG",
            "description": "Average loan disbursement amount"
        },

        # ---------- OUTSTANDING ----------
        "total_outstanding": {
            "column": "p.outstanding_amount",
            "aggregation": "SUM",
            "description": "Total outstanding loan balance"
        },

        "avg_outstanding": {
            "column": "p.outstanding_amount",
            "aggregation": "AVG",
            "description": "Average outstanding balance"
        },

        # ---------- future OUTSTANDING ----------
        "total_future_outstanding": {
            "column": "p.future_outstanding_estimate",
            "aggregation": "SUM",
            "description": "Total pending outstanding loan balance"
        },

        "average_pending_outstanding": {
            "column": "p.future_outstanding_estimate",
            "aggregation": "AVG",
            "description": "Average pending outstanding balance"
        },
        
        # ---------- DERIVED / RATIO ----------
        "outstanding_to_disbursement_ratio": {
            "type": "derived",
            "expression": """
            SUM(p.outstanding_amount) / NULLIF(SUM(l.amount), 0)
            """,
            "description": "Outstanding to disbursement ratio"
        }

    },

    "dimensions": {
        "city": {"column": "l.city"},
        "product": {"column": "l.product"},
        "product_type": {"column": "l.product_type"},
        "customer": {"column": "l.customer_id"},
        "delinquency_status": {"column":"p.delinquency_status"},
        "dpd_bucket": {
            "expression": """
            CASE
              WHEN p.days_past_due BETWEEN 0 AND 30 THEN '0-30'
              WHEN p.days_past_due BETWEEN 31 AND 60 THEN '31-60'
              WHEN p.days_past_due BETWEEN 61 AND 90 THEN '61-90'
              ELSE '90+'
            END
            """
        },
        "age_bucket": {
            "expression": """  
            Case 
            when l.age between 0 and 25 then '<=25'
            when l.age between 26 and 35 then '26-35'
            when l.age between 36 and 45 then '36-45'
            else '46+'
            end
            """
        },
         # ---------- TIME ----------
        "disbursement_month": {
            "expression": "DATE_TRUNC('month', l.created_date)",
            "description": "Loan disbursement month"
        },

        "disbursement_year": {
            "expression": "DATE_TRUNC('year', l.created_date)",
            "description": "Loan disbursement year"
        } 
        
    },

    "filters": {
        "dpd_range": {
            "type": "range",
            "column": "p.days_past_due",
            "operators": ["<", ">", "<=", ">=", "between","less than","greater than"]
        },
            "age_bucket": {
            "type": "categorical",
            "expression": """
            CASE
              WHEN l.age BETWEEN 0 AND 25 THEN '<=25'
              WHEN l.age BETWEEN 26 AND 35 THEN '26-35'
              WHEN l.age BETWEEN 36 AND 45 THEN '36-45'
              ELSE '46+'
            END
            """,
            "description": "Age bucket filter"
        },

        "product": {
            "type": "categorical",
            "column": "l.product"}
    },

    "joins": [
        "loan l JOIN payment p ON l.loan_id = p.loan_id"
    ]
}
