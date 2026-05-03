import frappe
import json


def generate():
    """Generate OpenAPI 3.0 spec for ERPNext / Frappe"""

    spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "ERPNext API",
            "description": "Auto-generated OpenAPI spec for ERPNext / Frappe",
            "version": "1.0.0"
        },
        "servers": [
            {"url": "http://iztechvalley.local:8000", "description": "Local Dev"}
        ],
        "components": {
            "securitySchemes": {
                "ApiKeyAuth": {
                    "type": "apiKey",
                    "in": "header",
                    "name": "Authorization",
                    "description": "Format: token API_KEY:API_SECRET"
                }
            },
            "schemas": {}
        },
        "security": [{"ApiKeyAuth": []}],
        "paths": {},
        "tags": []
    }

    doctypes = frappe.get_all(
        "DocType",
        filters={"istable": 0},
        fields=["name", "module", "issingle"],
        order_by="module, name"
    )

    modules_seen = set()

    for dt in doctypes:
        name = dt.name
        module = dt.module or "Other"
        is_single = dt.issingle

        if module not in modules_seen:
            spec["tags"].append({"name": module})
            modules_seen.add(module)

        try:
            meta = frappe.get_meta(name)
            properties = {"name": {"type": "string"}}
            for field in meta.fields:
                if field.fieldtype in ["Section Break", "Column Break", "Tab Break", "HTML", "Heading"]:
                    continue
                ftype = "string"
                if field.fieldtype in ["Int", "Long Int"]:
                    ftype = "integer"
                elif field.fieldtype in ["Float", "Currency", "Percent"]:
                    ftype = "number"
                elif field.fieldtype == "Check":
                    ftype = "boolean"

                properties[field.fieldname] = {
                    "type": ftype,
                    "description": (field.label or "")
                }

            schema_key = name.replace(" ", "_").replace("/", "_")
            spec["components"]["schemas"][schema_key] = {
                "type": "object",
                "properties": properties
            }
        except Exception as e:
            print(f"Skipping schema for {name}: {e}")
            continue

        encoded_name = name.replace(" ", "%20")
        schema_ref = name.replace(" ", "_").replace("/", "_")

        if not is_single:
            spec["paths"][f"/api/resource/{encoded_name}"] = {
                "get": {
                    "tags": [module],
                    "summary": f"List {name}",
                    "parameters": [
                        {"name": "fields", "in": "query", "schema": {"type": "string"}},
                        {"name": "filters", "in": "query", "schema": {"type": "string"}},
                        {"name": "limit_page_length", "in": "query", "schema": {"type": "integer"}, "example": 20},
                        {"name": "limit_start", "in": "query", "schema": {"type": "integer"}},
                        {"name": "order_by", "in": "query", "schema": {"type": "string"}}
                    ],
                    "responses": {"200": {"description": "OK"}}
                },
                "post": {
                    "tags": [module],
                    "summary": f"Create {name}",
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {"$ref": f"#/components/schemas/{schema_ref}"}
                            }
                        }
                    },
                    "responses": {"200": {"description": "Created"}}
                }
            }

            spec["paths"][f"/api/resource/{encoded_name}/{{name}}"] = {
                "get": {
                    "tags": [module],
                    "summary": f"Get {name}",
                    "parameters": [{"name": "name", "in": "path", "required": True, "schema": {"type": "string"}}],
                    "responses": {"200": {"description": "OK"}}
                },
                "put": {
                    "tags": [module],
                    "summary": f"Update {name}",
                    "parameters": [{"name": "name", "in": "path", "required": True, "schema": {"type": "string"}}],
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {"$ref": f"#/components/schemas/{schema_ref}"}
                            }
                        }
                    },
                    "responses": {"200": {"description": "Updated"}}
                },
                "delete": {
                    "tags": [module],
                    "summary": f"Delete {name}",
                    "parameters": [{"name": "name", "in": "path", "required": True, "schema": {"type": "string"}}],
                    "responses": {"202": {"description": "Deleted"}}
                }
            }

    spec["paths"]["/api/method/frappe.auth.get_logged_user"] = {
        "get": {"tags": ["Auth"], "summary": "Get logged user",
                "responses": {"200": {"description": "OK"}}}
    }
    spec["paths"]["/api/method/frappe.client.get_list"] = {
        "get": {"tags": ["Generic"], "summary": "Generic list",
                "parameters": [
                    {"name": "doctype", "in": "query", "required": True, "schema": {"type": "string"}},
                    {"name": "fields", "in": "query", "schema": {"type": "string"}},
                    {"name": "filters", "in": "query", "schema": {"type": "string"}}
                ],
                "responses": {"200": {"description": "OK"}}}
    }
    spec["paths"]["/api/method/frappe.client.get_count"] = {
        "get": {"tags": ["Generic"], "summary": "Count records",
                "parameters": [{"name": "doctype", "in": "query", "required": True, "schema": {"type": "string"}}],
                "responses": {"200": {"description": "OK"}}}
    }

    output = "/home/iztechvalley/frappe-bench/openapi.json"
    with open(output, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Generated: {output}")
    print(f"📊 Paths: {len(spec['paths'])}")
    print(f"📚 Tags: {len(spec['tags'])}")
    print(f"🔧 Schemas: {len(spec['components']['schemas'])}")
    return spec