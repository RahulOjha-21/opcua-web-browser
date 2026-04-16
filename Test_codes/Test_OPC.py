from opcua import Client, ua
import time

# 🔹 CONFIG
OPC_URL = "opc.tcp://192.168.41.161:4840"

# 🔹 Read Tags
TAGS_TO_MONITOR = [
    'ns=3;s="KITBIN1"."From_PC"."AMR_ID"',
    'ns=3;s="ML1A_OUT"."From_PC"."AMR_ID"',
    'ns=3;s="ML12_IN"."From_PC"."AMR_ID"'
]

# 🔹 Write Tag
RELEASE_TAG = 'ns=3;s="GLOBAL_VAR"."Conveyor_PLC"."Release AMR"'


def monitor_and_control():
    client = Client(OPC_URL)

    try:
        client.connect()
        print("✅ Connected to OPC UA Server")

        # Get nodes
        read_nodes = [client.get_node(tag) for tag in TAGS_TO_MONITOR]
        release_node = client.get_node(RELEASE_TAG)

        while True:
            try:
                values = []

                # 🔹 Read all tags
                for node in read_nodes:
                    val = node.get_value()
                    values.append(val)

                print(f"📊 Tag Values: {values}")

                # 🔹 Check condition (any non-zero)
                trigger = any(v != 0 for v in values)

                if trigger:
                    print("🚀 AMR Trigger Condition Met")

                    # Write TRUE (Boolean)
                    dv = ua.DataValue(ua.Variant(True, ua.VariantType.Boolean))
                    release_node.set_value(dv)

                    print("✅ Release AMR = TRUE written")

                else:
                    print("⏳ No AMR request")

                # 🔹 Wait 10 seconds
                time.sleep(10)

            except Exception as loop_error:
                print("⚠️ Loop Error:", loop_error)
                time.sleep(5)

    except Exception as e:
        print("❌ Connection Error:", e)

    finally:
        client.disconnect()
        print("🔌 Disconnected")


# 🔹 Run
if __name__ == "__main__":
    monitor_and_control()