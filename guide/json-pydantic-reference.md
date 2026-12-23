# JSON, Serialization, Deserialization & Pydantic

## 1. Data representation distinctions

| Representation | Example | Type |
|---|---|---|
| Python dictionary | `{"name": "Haseeb"}` | `dict` |
| Python string | `"Haseeb"` | `str` |
| JSON object | `{"name": "Haseeb"}` | JSON object |
| JSON array | `["Haseeb", "John"]` | JSON array |
| JSON string value | `"Haseeb"` | JSON string |
| JSON-encoded string | `'{"name": "Haseeb"}'` | Python `str` containing JSON |
| Pydantic model | `User(name="Haseeb")` | `User` instance |
| JavaScript object | `{name: "Haseeb"}` | `object` |

**Important:** JSON is a language-independent data format, not a Python data type. A JSON object is a key-value structure in that format. A JSON-encoded Python string can contain a JSON object, array, string value, or another JSON value.

```python
data = {"name": "Haseeb"}          # Python dict
json_str = '{"name": "Haseeb"}'    # Python str containing a JSON object
json_string_value = '"Haseeb"'     # Python str containing a JSON string value
```

The outer single quotes are Python string delimiters, not part of the JSON text.

## 2. Serialization and deserialization

- **Serialization:** Convert data or an object into a transferable or storable representation (for example, JSON text).
- **Deserialization:** Parse that representation to reconstruct data or objects.

```python
import json

data = {"name": "Haseeb"}

serialized = json.dumps(data)
print(type(serialized))  # <class 'str'>

deserialized = json.loads(serialized)
print(type(deserialized))  # <class 'dict'>
print(deserialized["name"])  # Haseeb
```

## 3. Pydantic (v2)

Pydantic is a Python library for data validation, type conversion, serialization, and deserialization using type hints.

```python
from pydantic import BaseModel, Field

class NutritionRequest(BaseModel):
    food_name: str
    grams: float = Field(default=100, gt=0)

request = NutritionRequest(food_name="Apple", grams="150")
print(request.grams)  # 150.0 (float)

# A negative quantity raises a ValidationError:
# NutritionRequest(food_name="Apple", grams=-5)
```

Pydantic can coerce compatible data types by default. Strict validation can be enabled when coercion is undesirable.

## 4. Python and Pydantic conversion syntax

```python
import json
from pydantic import BaseModel

class User(BaseModel):
    name: str

data = {"name": "Haseeb"}
json_str = '{"name": "Haseeb"}'
user = User(name="Haseeb")
```

| From | To | Syntax |
|---|---|---|
| Python dictionary | JSON-encoded string | `json.dumps(data)` |
| JSON-encoded string containing an object | Python dictionary | `json.loads(json_str)` |
| Python dictionary | Pydantic model | `User.model_validate(data)` |
| Python dictionary | Pydantic model | `User(**data)` |
| Pydantic model | Python dictionary | `user.model_dump()` |
| Pydantic model | JSON-compatible Python dictionary | `user.model_dump(mode="json")` |
| Pydantic model | JSON-encoded string | `user.model_dump_json()` |
| JSON-encoded string | Pydantic model | `User.model_validate_json(json_str)` |
| Pydantic model class | JSON Schema dictionary | `User.model_json_schema()` |

Note: `json.loads()` returns the Python representation of the JSON value, which is a dictionary only when the input represents a JSON object. The default `model_dump()` can preserve Python-specific types such as dates.

## 5. Conversion diagram

```mermaid
flowchart TD
    D["Python Dictionary"]
    M["Pydantic Model"]
    J["JSON-encoded String"]
    D -->|"model_validate() / User(**data)"| M
    M -->|"model_dump()"| D
    M -->|"model_dump_json()"| J
    J -->|"model_validate_json()"| M
    D -->|"json.dumps()"| J
    J -->|"json.loads()"| D
```

## 6. JSON file conversions

| From | To | Syntax |
|---|---|---|
| Python dictionary | JSON file | `json.dump(data, file)` |
| JSON file containing an object | Python dictionary | `json.load(file)` |

```python
with open("user.json", "w", encoding="utf-8") as file:
    json.dump(data, file)

with open("user.json", "r", encoding="utf-8") as file:
    restored = json.load(file)
```

## 7. JavaScript / TypeScript conversions

| From | To | Syntax |
|---|---|---|
| JavaScript object | JSON-encoded string | `JSON.stringify(data)` |
| JSON-encoded string containing an object | JavaScript object | `JSON.parse(jsonStr)` |
| HTTP JSON response | Parsed JavaScript data | `await response.json()` |

```typescript
const data = { name: "Haseeb" };
const jsonStr = JSON.stringify(data);
const parsed = JSON.parse(jsonStr);
```

## 8. Python vs. JSON vs. JavaScript data types

| Python | JSON | JavaScript |
|---|---|---|
| `dict` (string keys) | Object | `object` |
| `list` | Array | `Array` |
| `str` | String | `string` |
| `int`, `float` | Number | `number` |
| `True`, `False` | `true`, `false` | `boolean` |
| `None` | `null` | `null` |

JSON object keys must be strings. JSON supports fewer native value types than Python or JavaScript.

## 9. JSON library vs. Pydantic

| Feature | Python `json` | Pydantic |
|---|---|---|
| Serialization | Yes | Yes |
| Deserialization | Yes | Yes |
| Application schema validation | No | Yes |
| Type coercion based on a schema | No | Yes |
| Field constraints | No | Yes |
| Default field values | No | Yes |
| JSON Schema generation | No | Yes |
| Parsed output | Python data types | Validated model instance (model validation methods) |

## 10. Application in the AI Nutrition Assistant

```mermaid
flowchart TD
    A["React + TypeScript: JavaScript object"]
    B["HTTP request: JSON text"]
    C["FastAPI: NutritionRequest model"]
    D["Service layer: retrieval and processing"]
    E["NutritionResponse model"]
    F["HTTP response: JSON text"]
    G["React UI: parsed JavaScript data"]
    A -->|"JSON.stringify()"| B
    B -->|"JSON parsing + Pydantic validation"| C
    C --> D
    D --> E
    E -->|"Response serialization"| F
    F -->|"response.json()"| G
```

FastAPI normally handles request parsing, Pydantic validation, and response serialization automatically when request and response models are declared.

## 11. Key terminology

| Term | Meaning |
|---|---|
| Serialization | Converting data to a transferable or storable representation |
| Deserialization | Reconstructing data from a serialized representation |
| Validation | Checking data against a schema and constraints |
| Type coercion | Converting compatible data into an expected type |
| JSON Schema | Formal description of the expected JSON structure and constraints |

## 12. Quick memory tricks

- `dumps` / `loads`: Serialize to or parse from a string.
- `dump` / `load`: Write to or read from a file.
- `model_dump`: Extract data from a Pydantic model.
- `model_validate`: Validate input and construct a Pydantic model.
- `_json`: Work with JSON-formatted text rather than Python data structures.
- JSON Schema describes data; a JSON object contains data.
