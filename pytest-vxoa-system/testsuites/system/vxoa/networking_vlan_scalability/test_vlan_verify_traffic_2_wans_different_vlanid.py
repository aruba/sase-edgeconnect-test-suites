import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_verify_traffic_2_wans_different_vlanid
]
class TestVlanVerifyTraffic2WansDifferentVlanID(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49514: Verification of traffic when two WAN interfaces are configured with different VLAN ID
    author: ytan
    """
    def test_vlan_verify_traffic_2_wans_different_vlanid(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.vlan_ip = (lab_credentials.get('ip_1459'))
        self.wanNexthop = (lab_credentials.get('ip_1458'))
        self.step.genStep(('1. Create VLAN interfaces WAN0 and WAN1 with same VLAN IDs 20 with IP address/mask as ' + lab_credentials.get('ip_1361') + '/24 and ' + lab_credentials.get('ip_2282') + '/24'))
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.configureSubInterfaceVLANId(restData, interface_name="wan0", vlan_id=21)

        self.vlan_ip = (lab_credentials.get('ip_1466'))
        self.wanNexthop = (lab_credentials.get('ip_1465'))
        self.step.genStep('2. Create routes from tga to reach the wanem through WAN0 and WAN1 and vice versa.')
        restData = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.configureSubInterfaceVLANId(restData, interface_name="wan1", vlan_id=22)

        self.wanemsession.execute("ip link add link eth3 name eth3.21 type vlan id 21")
        self.wanemsession.execute(("ifconfig eth3.21 " + lab_credentials.get('ip_1458') + " netmask 255.255.255.0"))

        self.wanemsession.execute("ip link add link eth4 name eth4.22 type vlan id 22")
        self.wanemsession.execute(("ifconfig eth4.22 " + lab_credentials.get('ip_1465') + " netmask 255.255.255.0"))
        output = self.wanemsession.execute("ifconfig")
        self.step.genInfo(output)

        routes = self.wanemsession.execute("ip route").splitlines()
        for route in routes:
            if route.startswith("10.21.123.") or route.startswith("10.21.125."):
                self.wanemsession.execute("ip route del %s" % route)
        self.wanemsession.execute(("ip route del " + lab_credentials.get('ip_1459') + " via " + lab_credentials.get('ip_1404') + " dev eth1"))
        self.wanemsession.execute(("ip route add " + lab_credentials.get('ip_1419') + "/24 via " + lab_credentials.get('ip_1459') + " dev eth3.21"))
        self.wanemsession.execute(("ip route add " + lab_credentials.get('ip_1435') + "/24 via " + lab_credentials.get('ip_1466') + " dev eth4.22"))

        self.tgs[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_1457') + "/24 via " + lab_credentials.get('ip_1422') + " dev eth1"))
        self.tgs[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_1464') + "/24 via " + lab_credentials.get('ip_1436') + " dev eth2"))

        output = self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1458') + " -c 10"), timeout=40)
        self.step.genInfo(output)
        assert_true("10 received" in output)

        output = self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1465') + " -c 10"), timeout=40)
        self.step.genInfo(output)
        assert_true("10 received" in output or "9 received" in output or "8 received" in output)

    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')

        self.orig_deploymentjson = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        restData =  copy.deepcopy(self.orig_deploymentjson)
        self.wanemsession = createWanemCliSession()

    def configureSubInterfaceVLANId(self, json_data, interface_name="lan0", vlan_id=10):
        subInterface_data = {
          "ip": self.vlan_ip,
          "mask": "24",
          "vlan": str(vlan_id),
          "subif": None,
          "wanNexthop": self.wanNexthop if interface_name.startswith("wan") else "",
          "wanSide": False if interface_name.startswith("lan") else True,
          "lanSide": False if interface_name.startswith("wan") else True,
          "dhcp": False,
          "harden": 0,
          "behindNAT": "none",
          "label": "",
          "maxBW": {}
        }
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"].append(subInterface_data)
                break
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2])
        self.step.genInfo(ret)

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[2])
        self.spsessions[2].execute("wr m")
        self.wanemsession.execute("ip link delete eth3.21")
        self.wanemsession.execute("ip link delete eth4.22")
        self.tgs[0]["tgsess"].execute(("ip route del " + lab_credentials.get('ip_1457') + "/24 via " + lab_credentials.get('ip_1422') + " dev eth1"))
        self.tgs[0]["tgsess"].execute(("ip route del " + lab_credentials.get('ip_1464') + "/24 via " + lab_credentials.get('ip_1436') + " dev eth2"))

