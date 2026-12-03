import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_drop_diff_vlantag_traffic_on_lan_vlan_interface
]
class TestVlanDropDifftagTrafficOnLanVlanInterface(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49521: Verify that VLAN tagged LAN interface drops the packets when LAN client send different VLAN tagged packets
    author: ytan
    """
    def test_vlan_drop_diff_vlantag_traffic_on_lan_vlan_interface(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep(('1. Configure LAN0 interface with VLAN ID 20 and with IP address ' + lab_credentials.get('ip_1362') + '/24'))
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.orig_deploymentjson = copy.deepcopy(restData)
        self.configureVLANId(restData, interface_name="lan0", vlan_id=20)

        output = self.spsessions[2].execute("show interfaces lan0.20")
        assert_true("%s" % self.tb_para["ecvc-lan0-ip"] in output)

        self.step.genStep(("2. From tga ping the IP address " + lab_credentials.get('ip_1362') + " with vlan tag of 22 and capture the packets on ECVA LAN0 interface."))
        self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.20 type vlan id 20")
        self.tgs[0]["tgsess"].execute(("ifconfig eth1.20 " + lab_credentials.get('ip_1428') + " netmask 255.255.255.0"))
        self.tgs[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_1422') + "/32 via " + lab_credentials.get('ip_1428') + " dev eth1.20"))
        time.sleep(20)
        output = self.tgs[0]["tgsess"].execute("ping %s -I eth1.20 -c 10" % self.tb_para["ecvc-lan0-ip"], timeout=30)
        self.step.genInfo(output)
        assert_true("10 received" in output)

        self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.22 type vlan id 22")
        self.tgs[0]["tgsess"].execute(("ifconfig eth1.22 " + lab_credentials.get('ip_1429') + " netmask 255.255.255.0"))
        self.tgs[0]["tgsess"].execute(("ip route del " + lab_credentials.get('ip_1422') + "/32 via " + lab_credentials.get('ip_1428') + " dev eth1.20"))
        self.tgs[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_1422') + "/32 via " + lab_credentials.get('ip_1429') + " dev eth1.22"))
        self.spsessions[2].execute("tcpdump -i lan0 icmp", timeout=5)
        output = self.tgs[0]["tgsess"].execute("ping %s -I eth1.22 -c 10" % self.tb_para["ecvc-lan0-ip"], timeout=30)
        assert_true("100% packet loss" in output)
        output = self.spsessions[2].execute('\003')
        self.step.genInfo(output)
        assert_true((lab_credentials.get('ip_1429')) not in output)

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
        self.tgs[0]["tgsess"].execute("ip link delete eth1.20")
        self.tgs[0]["tgsess"].execute("ip link delete eth1.22")
        self.spsessions[2].execute("wr m")

