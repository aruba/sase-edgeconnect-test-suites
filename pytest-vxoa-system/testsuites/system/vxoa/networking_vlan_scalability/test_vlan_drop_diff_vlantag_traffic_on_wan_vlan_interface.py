import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_drop_diff_vlantag_traffic_on_wan_vlan_interface
]
class TestVlanDropDifftagTrafficOnWanVlanInterface(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49523: Verify that VLAN tagged WAN interface drops the packets when it receives different VLAN tagged packets
    author: ytan
    """
    def test_vlan_drop_diff_vlantag_traffic_on_wan_vlan_interface(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep(('1. Configure WAN0 interface with VLAN ID 20 and with IP address ' + lab_credentials.get('ip_1361') + '/24'))
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.orig_deploymentjson = copy.deepcopy(restData)
        self.configureVLANId(restData, interface_name="wan0", vlan_id=20)

        output = self.spsessions[2].execute("show interfaces wan0.20")
        assert_true("%s" % self.tb_para["ecvc-wan0-ip"] in output)

        self.step.genStep(("2. From wanem ping the IP address " + lab_credentials.get('ip_1361') + " with vlan tag of 22 and capture the packets on ECVA WAN0 interface."))
        self.wanemsession.execute("ip link add link eth3 name eth3.20 type vlan id 20")
        self.wanemsession.execute(("ifconfig eth3.20 " + lab_credentials.get('ip_1432') + " netmask 255.255.255.0"))
        self.wanemsession.execute(("ip route add " + lab_credentials.get('ip_1434') + "/32 via " + lab_credentials.get('ip_1432') + " dev eth3.20"))
        time.sleep(20)
        output = self.wanemsession.execute("ping %s -I eth3.20 -c 10" % self.tb_para["ecvc-wan0-ip"], timeout=30)
        assert_true("10 received" in output)

        self.wanemsession.execute("ip link add link eth3 name eth3.22 type vlan id 22")
        self.wanemsession.execute(("ifconfig eth3.22 " + lab_credentials.get('ip_1433') + " netmask 255.255.255.0"))
        self.wanemsession.execute(("ip route del " + lab_credentials.get('ip_1434') + "/32 via " + lab_credentials.get('ip_1432') + " dev eth3.20"))
        self.wanemsession.execute(("ip route add " + lab_credentials.get('ip_1434') + "/32 via " + lab_credentials.get('ip_1433') + " dev eth3.22"))
        self.spsessions[2].execute("tcpdump -i wan0.20 icmp", timeout=5)
        output = self.wanemsession.execute("ping %s -I eth3.22 -c 10" % self.tb_para["ecvc-wan0-ip"], timeout=30)
        assert_true("100% packet loss" in output)
        output = self.spsessions[2].execute('\003')
        assert_true((lab_credentials.get('ip_1433')) not in output)

    def init(self):
        self.wanemsession = createWanemCliSession()

    def configureVLANId(self, json_data, interface_name="lan0", vlan_id=10):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"][0]["vlan"] = str(vlan_id)
                break
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2])
        self.step.genInfo(ret)

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[2])
        self.wanemsession.execute("ip link delete eth3.20")
        self.wanemsession.execute("ip link delete eth3.22")
        self.spsessions[2].execute("wr m")

