from opcua import Client
import json

# 🔹 CONFIG
OPC_URL = "opc.tcp://192.168.136.202:4840"  
NODE_ID = 'ns=3;s="C15"."From_PC"."DEST_ACK_RECEIVED_FROM_IPC"'


# 🔹 Safe JSON serializer (fixes set, datetime, OPC objects)
def serialize(obj):
    try:
        if isinstance(obj, set):
            return list(obj)
        elif hasattr(obj, "to_string"):
            return obj.to_string()
        else:
            return str(obj)
    except:
        return str(obj)


def get_full_tag_details(endpoint, node_id):
    client = Client(endpoint)

    try:
        client.connect()
        print("✅ Connected to OPC UA Server")

        node = client.get_node(node_id)

        data = {}

        # 🔹 Node Info
        data["node_id"] = node.nodeid.to_string()

        # 🔹 Basic Attributes
        try:
            data["display_name"] = node.get_display_name().Text
        except:
            data["display_name"] = None

        try:
            data["browse_name"] = str(node.get_browse_name())
        except:
            data["browse_name"] = None

        try:
            desc = node.get_description()
            data["description"] = desc.Text if desc else None
        except:
            data["description"] = None

        try:
            data["node_class"] = str(node.get_node_class())
        except:
            data["node_class"] = None

        # 🔹 DataValue (Value + Status + Timestamp)
        try:
            dv = node.get_data_value()
            data["value"] = dv.Value.Value
            data["status_code"] = str(dv.StatusCode)
            data["source_timestamp"] = dv.SourceTimestamp
            data["server_timestamp"] = dv.ServerTimestamp
        except:
            data["value"] = None

        # 🔹 Data Type
        try:
            data["data_type"] = str(node.get_data_type_as_variant_type())
        except:
            data["data_type"] = None

        # 🔹 Access Levels (convert set → list)
        try:
            data["access_level"] = list(node.get_access_level())
        except:
            data["access_level"] = None

        try:
            data["user_access_level"] = list(node.get_user_access_level())
        except:
            data["user_access_level"] = None

        # 🔹 Array Info
        try:
            data["value_rank"] = node.get_value_rank()
        except:
            data["value_rank"] = None

        try:
            data["array_dimensions"] = node.get_array_dimensions()
        except:
            data["array_dimensions"] = None

        # 🔹 Sampling & History
        try:
            data["min_sampling_interval"] = node.get_min_sampling_interval()
        except:
            data["min_sampling_interval"] = None

        try:
            data["historizing"] = node.get_historizing()
        except:
            data["historizing"] = None

        # 🔹 Write Masks
        try:
            data["write_mask"] = node.get_write_mask()
        except:
            data["write_mask"] = None

        try:
            data["user_write_mask"] = node.get_user_write_mask()
        except:
            data["user_write_mask"] = None

        # 🔹 Engineering Units
        try:
            eu = node.get_child("0:EngineeringUnits").get_value()
            data["engineering_unit"] = eu.DisplayName.Text
        except:
            data["engineering_unit"] = None

        # 🔹 EURange
        try:
            eurange = node.get_child("0:EURange").get_value()
            data["eu_range"] = {
                "low": eurange.Low,
                "high": eurange.High
            }
        except:
            data["eu_range"] = None

        # 🔹 Instrument Range
        try:
            irange = node.get_child("0:InstrumentRange").get_value()
            data["instrument_range"] = {
                "low": irange.Low,
                "high": irange.High
            }
        except:
            data["instrument_range"] = None

        # 🔹 Parent Node
        try:
            parent = node.get_parent()
            data["parent"] = {
                "node_id": parent.nodeid.to_string(),
                "name": parent.get_display_name().Text
            }
        except:
            data["parent"] = None

        # 🔹 Children
        try:
            children = node.get_children()
            child_list = []
            for c in children:
                try:
                    child_list.append({
                        "node_id": c.nodeid.to_string(),
                        "name": c.get_display_name().Text,
                        "class": str(c.get_node_class())
                    })
                except:
                    pass
            data["children"] = child_list
        except:
            data["children"] = []

        # 🔹 References
        try:
            refs = node.get_references()
            ref_list = []
            for r in refs:
                ref_list.append({
                    "ref_type": str(r.ReferenceTypeId),
                    "node_id": r.NodeId.to_string(),
                    "browse_name": str(r.BrowseName)
                })
            data["references"] = ref_list
        except:
            data["references"] = []

        return data

    except Exception as e:
        return {"error": str(e)}

    finally:
        client.disconnect()
        print("🔌 Disconnected")


# 🔹 Run Script
if __name__ == "__main__":
    details = get_full_tag_details(OPC_URL, NODE_ID)

    # ✅ Safe JSON print (no crash)
    print(json.dumps(details, indent=2, default=serialize))