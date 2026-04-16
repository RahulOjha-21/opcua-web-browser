
import logging
from flask import Flask, render_template, jsonify, request
from opcua import Client, ua


# Setup logging
logging.basicConfig(
    filename="mainapp.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
app = Flask(__name__)

OPC_URL = "opc.tcp://192.168.136.209:4840"

# Global connection state
connection_state = {
    "client": None,
    "endpoint": None,
    "connected": False
}


def parse_access_level(access_level):
    """
    Parse access level which can be either:
    - An integer (bitmask): 1=read, 2=write, 3=read+write
    - A set of AccessLevel enums with names like 'CurrentRead', 'CurrentWrite'
    Returns: (has_read, has_write)
    """
    has_read = False
    has_write = False
    
    if access_level is None:
        return True, True
    
    # If it's a set (of AccessLevel enums)
    if isinstance(access_level, set):
        access_str = str(access_level).lower()
        if 'read' in access_str:
            has_read = True
        if 'write' in access_str:
            has_write = True
        # If it's a non-empty set but we couldn't detect read/write, default to both
        if access_level and not has_read and not has_write:
            has_read = has_write = True
    # If it's an integer (bitmask)
    elif isinstance(access_level, int):
        if access_level & 1:
            has_read = True
        if access_level & 2:
            has_write = True
    
    return has_read, has_write


@app.route("/")
def home():
    logging.info("Home page accessed")
    return render_template("index.html", opc_url=OPC_URL)


# 🔥 Browse node (detect folder or tag)

@app.route("/api/browse")
def browse():
    node_id = request.args.get("node")
    endpoint = request.args.get("endpoint") or OPC_URL
    logging.info(f"Browse request: node={node_id}, endpoint={endpoint}")
    try:
        client = Client(endpoint)
        client.connect()
        node = client.get_node(node_id)
        children = node.get_children()
        result = []
        for child in children:
            try:
                child_id = child.nodeid.to_string()
                name = child.get_display_name().Text
                grand_children = child.get_children()
                if len(grand_children) == 0:
                    node_type = "tag"
                    # Try to get access level and data type
                    try:
                        try:
                            access_level = child.get_access_level()
                            logging.info(f"Tag {name} access_level raw value: {access_level}")
                            has_read, has_write = parse_access_level(access_level)
                        except Exception as e:
                            logging.info(f"Could not determine access level for {name}: {e}")
                            has_read, has_write = True, True
                        
                        access = []
                        if has_read:
                            access.append("read")
                        if has_write:
                            access.append("write")
                        
                        # If no access determined, assume read+write
                        if not access:
                            access = ["read", "write"]
                            
                        datatype = str(child.get_data_type_as_variant_type())
                    except Exception as ex:
                        access = ["read", "write"]  # Default to both
                        datatype = "Unknown"
                        logging.warning(f"Failed to get access/type for {name}: {ex}")
                    result.append({
                        "id": child_id,
                        "name": name,
                        "type": node_type,
                        "access": access,
                        "datatype": datatype
                    })
                else:
                    node_type = "folder"
                    result.append({
                        "id": child_id,
                        "name": name,
                        "type": node_type
                    })
            except Exception as ex:
                logging.warning(f"Error processing child node: {ex}")
        client.disconnect()
        logging.info(f"Browse success: {len(result)} nodes returned")
        return jsonify({"status": "OK", "nodes": result})
    except Exception as e:
        logging.error(f"Browse error: {e}")
        return jsonify({"status": "Error", "message": str(e)})


# 🔥 Read tag value

@app.route("/api/read")
def read():
    node_id = request.args.get("node")
    endpoint = request.args.get("endpoint") or OPC_URL
    logging.info(f"Read request: node={node_id}, endpoint={endpoint}")
    try:
        client = Client(endpoint)
        client.connect()
        node = client.get_node(node_id)

        attributes = {}

        # 🔹 DataValue (Value + Status + Timestamp)
        try:
            dv = node.get_data_value()
            attributes['value'] = dv.Value.Value
            attributes['status_code'] = str(dv.StatusCode)
            attributes['source_timestamp'] = str(dv.SourceTimestamp)
            attributes['server_timestamp'] = str(dv.ServerTimestamp)
        except Exception as e:
            logging.warning(f"Could not read DataValue for {node_id}: {e}")
            try:
                attributes['value'] = node.get_value()
            except Exception:
                attributes['value'] = None
            attributes['status_code'] = 'N/A'
            attributes['source_timestamp'] = 'N/A'
            attributes['server_timestamp'] = 'N/A'

        attributes['node_id'] = node_id

        # 🔹 Basic Info
        try:
            attributes['display_name'] = node.get_display_name().Text
        except Exception:
            attributes['display_name'] = 'N/A'

        try:
            attributes['browse_name'] = str(node.get_browse_name())
        except Exception:
            attributes['browse_name'] = 'N/A'

        try:
            desc = node.get_description()
            attributes['description'] = desc.Text if desc else 'N/A'
        except Exception:
            attributes['description'] = 'N/A'

        try:
            attributes['node_class'] = str(node.get_node_class())
        except Exception:
            attributes['node_class'] = 'N/A'

        # 🔹 Data Type
        try:
            attributes['datatype'] = str(node.get_data_type_as_variant_type())
        except Exception:
            attributes['datatype'] = 'N/A'

        # 🔹 Access Level
        access = []
        try:
            access_level = node.get_access_level()
            has_read, has_write = parse_access_level(access_level)
            if has_read:
                access.append("read")
            if has_write:
                access.append("write")
        except Exception:
            pass
        attributes['access'] = access if access else ["unknown"]

        # 🔹 Value Rank & Arrays
        try:
            attributes['value_rank'] = node.get_value_rank()
        except Exception:
            attributes['value_rank'] = 'N/A'

        try:
            attributes['array_dimensions'] = node.get_array_dimensions()
        except Exception:
            attributes['array_dimensions'] = 'N/A'

        # 🔹 Sampling & History
        try:
            attributes['min_sampling_interval'] = node.get_min_sampling_interval()
        except Exception:
            attributes['min_sampling_interval'] = 'N/A'

        try:
            attributes['historizing'] = node.get_historizing()
        except Exception:
            attributes['historizing'] = 'N/A'

        # 🔹 Write Masks
        try:
            attributes['write_mask'] = node.get_write_mask()
        except Exception:
            attributes['write_mask'] = 'N/A'

        try:
            attributes['user_write_mask'] = node.get_user_write_mask()
        except Exception:
            attributes['user_write_mask'] = 'N/A'

        # 🔹 Engineering Units (IMPORTANT)
        try:
            eu_value = node.get_child("0:EngineeringUnits").get_value()
            attributes['engineering_unit'] = str(eu_value.DisplayName.Text)
        except Exception:
            attributes['engineering_unit'] = 'N/A'

        # 🔹 EURange (Min/Max)
        try:
            eurange = node.get_child("0:EURange").get_value()
            attributes['eu_range'] = {
                "low": eurange.Low,
                "high": eurange.High
            }
        except Exception:
            attributes['eu_range'] = 'N/A'

        client.disconnect()
        logging.info(f"Read success: node={node_id}, value={attributes.get('value')}")

        return jsonify({
            "status": "OK",
            "attributes": attributes
        })
    except Exception as e:
        logging.error(f"Read error: {e}")
        return jsonify({"status": "Error", "message": str(e)})


@app.route("/api/write", methods=["POST"])
def write():
    data = request.get_json()
    node_id = data.get("node")
    value = data.get("value")
    endpoint = request.args.get("endpoint") or OPC_URL

    logging.info(f"Write request: node={node_id}, value={value}, endpoint={endpoint}")

    try:
        client = Client(endpoint)
        client.connect()
        node = client.get_node(node_id)
        variant_type = node.get_data_type_as_variant_type()

        def convert_value(value, variant_type):
            if variant_type in [
                ua.VariantType.Int16, ua.VariantType.Int32,
                ua.VariantType.Int64, ua.VariantType.UInt16,
                ua.VariantType.UInt32, ua.VariantType.UInt64
            ]:
                return int(value)
            elif variant_type in [
                ua.VariantType.Float, ua.VariantType.Double
            ]:
                return float(value)
            elif variant_type == ua.VariantType.Boolean:
                if isinstance(value, str):
                    return value.lower() in ["true", "1", "yes"]
                return bool(value)
            elif variant_type == ua.VariantType.String:
                return str(value)
            else:
                return value

        converted_value = convert_value(value, variant_type)
        
        write_success = False
        write_error = None
        write_method = None
        
        try:
            node.set_value(converted_value, varianttype=variant_type)
            write_success = True
            write_method = 'set_value'
            logging.info(f"Write success via set_value: node={node_id}, value={converted_value}")
        except Exception as set_value_error:
            write_error = str(set_value_error)
            logging.warning(f"set_value failed: {set_value_error}, trying set_data_value...")
            try:
                node.set_data_value(converted_value, varianttype=variant_type)
                write_success = True
                write_method = 'set_data_value'
                logging.info(f"Write success via set_data_value: node={node_id}, value={converted_value}")
            except Exception as set_data_value_error:
                logging.warning(f"set_data_value failed: {set_data_value_error}, trying set_attribute...")
                try:
                    from opcua.ua import AttributeIds, DataValue
                    variant = ua.Variant(converted_value, variant_type)
                    dv = DataValue(variant)
                    node.set_attribute(AttributeIds.Value, dv)
                    write_success = True
                    write_method = 'set_attribute'
                    logging.info(f"Write success via set_attribute: node={node_id}, value={converted_value}")
                except Exception as set_attr_error:
                    logging.error(f"set_attribute also failed: {set_attr_error}")
                    write_error = f"set_value: {set_value_error}, set_data_value: {set_data_value_error}, set_attribute: {set_attr_error}"
        
        client.disconnect()
        
        if write_success:
            response = {
                "status": "OK",
                "value_written": converted_value,
                "type": str(variant_type)
            }
            if write_method:
                response["write_method"] = write_method
            return jsonify(response)
        else:
            return jsonify({
                "status": "Error",
                "message": f"Failed to write value: {write_error}"
            })

    except Exception as e:
        logging.error(f"Write error: {e}")
        return jsonify({
            "status": "Error",
            "message": str(e)})


# 🔥 Health check for connection status
@app.route("/api/health")
def health():
    endpoint = request.args.get("endpoint") or OPC_URL
    logging.info(f"Health check: endpoint={endpoint}")
    try:
        client = Client(endpoint)
        client.connect()
        # Simple check: get root node
        root = client.get_root_node()
        client.disconnect()
        logging.info("Health check: Connected")
        return jsonify({"status": "OK", "message": "Connected"})
    except Exception as e:
        logging.error(f"Health check failed: {e}")
        return jsonify({"status": "Error", "message": str(e)})


# Connect to OPC UA server
@app.route("/api/connect", methods=["POST"])
def connect():
    global connection_state
    endpoint = request.json.get("endpoint") or OPC_URL
    
    try:
        # Disconnect existing connection if any
        if connection_state["client"] is not None:
            try:
                connection_state["client"].disconnect()
            except:
                pass
        
        # Create new connection
        logging.info(f"Attempting to connect to: {endpoint}")
        client = Client(endpoint)
        client.connect()
        
        # Verify connection
        root = client.get_root_node()
        
        connection_state["client"] = client
        connection_state["endpoint"] = endpoint
        connection_state["connected"] = True
        
        logging.info(f"Successfully connected to: {endpoint}")
        return jsonify({"status": "OK", "message": "Connected successfully", "connected": True})
    except Exception as e:
        connection_state["connected"] = False
        logging.error(f"Connection failed: {e}")
        return jsonify({"status": "Error", "message": str(e), "connected": False})


# Disconnect from OPC UA server
@app.route("/api/disconnect", methods=["POST"])
def disconnect():
    global connection_state
    try:
        if connection_state["client"] is not None:
            connection_state["client"].disconnect()
            connection_state["client"] = None
        
        connection_state["connected"] = False
        connection_state["endpoint"] = None
        
        logging.info("Disconnected from OPC UA server")
        return jsonify({"status": "OK", "message": "Disconnected successfully", "connected": False})
    except Exception as e:
        logging.error(f"Disconnection error: {e}")
        return jsonify({"status": "Error", "message": str(e)})


# Get connection status
@app.route("/api/status")
def get_status():
    return jsonify({
        "connected": connection_state["connected"],
        "endpoint": connection_state["endpoint"]
    })


# Endpoint to fetch last 200 lines of the log file with structured data
@app.route("/api/logs")
def get_logs():
    try:
        with open("mainapp.log", "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # Parse logs and extract log level
        parsed_logs = []
        for line in lines[-200:]:
            log_entry = {
                "raw": line.rstrip(),
                "level": "INFO"  # Default level
            }
            
            # Detect log level from the line
            if " ERROR " in line:
                log_entry["level"] = "ERROR"
            elif " WARNING " in line:
                log_entry["level"] = "WARNING"
            elif " INFO " in line:
                log_entry["level"] = "INFO"
            
            parsed_logs.append(log_entry)
        
        return jsonify({"status": "OK", "logs": parsed_logs})
    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)})

if __name__ == "__main__":
    logging.info("Starting Flask app on port 5100")
    app.run(host="0.0.0.0", port=5100, debug=True)
