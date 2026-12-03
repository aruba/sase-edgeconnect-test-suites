import pytest
import time
import os
import sys
import base64

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc69_nac_mac_auth_preconfiguration
]
class TestTC69NACMacAuthPreconfiguration(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-xxxxx:
        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc69_nac_mac_auth_preconfiguration(self):
        label_id = self.get_label_id(label_names=["Data"], int_type="lan")
        self.addloopback(sps=[self.sp1], interface=self.loopbackint, ip=self.loopbackip, mask=self.loopbackmask,
                         label=label_id[0], zone="Default")
        time.sleep(60)

        file_path = os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/"
        sp_name = self.sp1['name']
        self.preconfig_res = None
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'] == sp_name:
                self.app_info = [app['serial'].replace("-", ''), app['id']]
                break
        self.step.genStep("Appliance details to apply preconfig: %s" % self.app_info)

        with open(file_path + "nac_mac_preconfig.yaml", "r") as file_des:
            encoded_string = "data:application/octet-stream;base64," + base64.b64encode(file_des.read().encode()).decode()
        with open("temp.yaml", 'w') as fw:
            fw.write(encoded_string)
        with open('temp.yaml', 'r') as f:
            self.configData = f.read().split(',')[1]

        data = {
            "name": "nac_preconfig",
            "serialNum": self.app_info[0],  # should be appliance serial num
            "tag": "",
            "comment": "",
            "autoApply": False,
            "configData": self.configData
        }
        self.step.genStep("Post pre configuration data")
        self.preconfig_res = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, data)
        self.step.genStep("Apply preconfiguration to already aproved appliance")
        postGmsRestSession(
            GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfig_res["id"], self.app_info[1]), {})
        self.step.genStep("Verify the status of preconfiguration after 5 sec:")
        time.sleep(5)
        status = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfig_res["id"])[
            "completionstatus"]
        assert_true(status)
        time.sleep(30)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="MAC")
        self.abortPingTraffic(self.tg_client1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'to_SQA-AUTO9-ECVC_Default'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client1['datapath_ip'], dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.abortPingTraffic(self.tg_client1)

    def tearDown(self):
        self.step.genStep("Remove added pre config")
        deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfig_res["id"])
        self.abortPingTraffic(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.deleteLoopback(sp=self.sp1, interfaces=[self.loopbackint])
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

