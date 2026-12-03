import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_drop_untag_traffic_on_lan_vlan_interface
]
class TestVlanDropUntagTrafficOnLanVlanInterface(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49520: Verify that VLAN tagged LAN interface drops the traffic when LAN client send un-tagged packets
    author: ytan
    """
    def test_vlan_drop_untag_traffic_on_lan_vlan_interface(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep(('1. Configure LAN0 interface with VLAN ID 20 and with IP address ' + lab_credentials.get('ip_1362') + '/24'))
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.orig_deploymentjson = copy.deepcopy(restData)
        self.configureVLANId(restData, interface_name="lan0", vlan_id=20)

        output = self.spsessions[2].execute("show interfaces lan0.20")
        assert_true("%s" % self.tb_para["ecvc-lan0-ip"] in output)

        self.step.genStep(("2. From tga ping the IP address " + lab_credentials.get('ip_1362') + " and capture the packets on ECVA LAN0.21 interface."))
        self.spsessions[2].execute("tcpdump -i lan0 icmp", timeout=5)

        output = self.tgs[0]["tgsess"].execute("ping %s -c 10" % self.tb_para["ecvc-lan0-ip"], timeout=30)
        assert_true("100% packet loss" in output)
        output = self.spsessions[2].execute('\003')
        assert_false((lab_credentials.get('ip_1422') + " >") in output)

    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')

    def configureVLANId(self, json_data, interface_name="lan0", vlan_id=10):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"][0]["vlan"] = str(vlan_id)
                break
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2])
        self.step.genInfo(ret)

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[2])
        self.spsessions[2].execute("wr m")

