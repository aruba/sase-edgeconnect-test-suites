import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_compatibility_with_firewall_zones_on_100_vlan_lan
]
class TestVlanCompWithFirewallZonesOn100Lan(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49535: Verify the VLAN compatibility with Firewall zones on LAN interfaces
    author: ytan
    """
    def test_vlan_compatibility_with_firewall_zones_on_100_vlan_lan(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. From the appliance deployment page, configure 100 VLAN interfaces on LAN network')
        self.configureSubInterfaceFromAppliance(self.c_deployment, interface_name="lan0", num=self.max_vlan, start=131)
        self.configVlanOnTG(num=self.max_vlan, start=131)

        self.step.genStep("2. From tga initiate traffic to 'WAN' of ECVA matching the IP address of the VLAN interfaces (the FW_Zones are in 'default' zone)")
        self.test_vlans_lan = [random.randint(131, 160), random.randint(161, 190), random.randint(191, 131+(self.max_vlan-1))]
        self.step.genInfo("Choose random vlans to test: %s" % str(self.test_vlans_lan))
        for vlan in self.test_vlans_lan:
            self.configRouteOnTG(vlan)
            self.configRouteOnWanEM(vlan)
            output = self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1431') + " -c 10"))
            assert_true("10 received" in output)
            self.step.genInfo("Vlan %d is allowed." % vlan)

        self.step.genStep("3. Edit the deployment page and assign Firewall Zones to all the LAN interfaces and configure the 'WAN0' to be in 'WAN' zone.")
        zones_data = getGmsRestSession(GmsRestURL.ZONES)
        self.step.genInfo(zones_data)
        zones_nextid_data = getGmsRestSession(GmsRestURL.ZONES_NEXTID)
        self.zone_id = zones_nextid_data["nextId"]
        zones_new = {
                      self.zone_id: {
                        "name": "yotan_fz"
                      }
                    }
        ret = postGmsRestSession(GmsRestURL.ZONES, zones_new)
        self.step.genInfo(ret)

        self.c_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.configVLANZoneForLAN(self.c_deployment, interface_name="lan0")

        self.step.genStep("4. From tga initiate traffic to 'WAN' of ECVA matching the IP address of VLAN interfaces.")
        for vlan in self.test_vlans_lan:
            self.configRouteOnTG(vlan)
            self.configRouteOnWanEM(vlan)
            output = self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1431') + " -c 10"))
            assert_true("100% packet loss" in output)
            self.step.genInfo("Vlan %d is denied." % vlan)

        self.step.genStep("5. Modify the Security policy matrix to explicitly permit the required Zone pair not to deny the traffic. ")
        self.configVLANZoneAllowAll()
        for vlan in self.test_vlans_lan:
            self.configRouteOnTG(vlan)
            self.configRouteOnWanEM(vlan)
            time.sleep(20)
            output = self.tgs[0]["tgsess"].execute(("ping " + lab_credentials.get('ip_1431') + " -c 10"))
            assert_true("10 received" in output)
            self.step.genInfo("Vlan %d is allowed." % vlan)

    def configRouteOnTG(self, vlan):
        output = self.tgs[0]["tgsess"].execute("ip route | grep  'via.*eth1\.%d'" % vlan)
        lines = output.splitlines()
        for line in lines:
            self.tgs[0]["tgsess"].execute("ip route del %s" % line)

        self.tgs[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_1430') + "/24 via 10.21.%d.10 dev eth1.%d") % (vlan, vlan))

    def configRouteOnWanEM(self, vlan):
        output = self.wanemsession.execute("ip route | grep  'via.*eth3\.%d'" % vlan)
        lines = output.splitlines()
        for line in lines:
            self.wanemsession.execute("ip route del %s" % line)

        self.wanemsession.execute(("ip route add 10.21.%d.20 via " + lab_credentials.get('ip_1434') + " dev eth3") % vlan)

    def configVlanOnTG(self, num=100, start=131):
        for vlan in range(start, start + num):
            self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.%d type vlan id %d" % (vlan, vlan))
            self.tgs[0]["tgsess"].execute(("ifconfig eth1.%d 10.21.%d.20 netmask 255.255.255.0") % (vlan, vlan))

    def configVLANZoneForLAN(self, json_data, interface_name="lan0"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for ip in mIf["applianceIPs"]:
                    ip["zone"] = self.zone_id

        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2])
        return ret

    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.c_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.step.genInfo(json.dumps(self.c_deployment))
        self.orig_deploymentjson = copy.deepcopy(self.c_deployment)
        self.wanemsession = createWanemCliSession()
        self.orig_smap = applianceGetBySp(RestURL.SECURITY_MAPS, self.sps[2])

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100, start=131):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    vlan_next = "10.21.%d.1" % i
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next if interface_name.startswith("wan") else "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo("Add vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2])
        return ret

    def verifyVLANIPAndId(self, json_data, interface_name="lan0", num=100, start=131):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                i = start
                for item in mIf["applianceIPs"][1:]:
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = i
                    i = i + 1
                    assert_true(item["ip"] == vlan_ip)
                    assert_true(item["vlan"] == vlan_id)
                if i == num + start:
                    return True
        return False

    def tearDown_Case(self):
        zones_new = {}
        postGmsRestSession(GmsRestURL.ZONES, zones_new)
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson, self.sps[2])
        self.orig_smap = {
                "data": {
                    "map1": {}
                },
                "options": {
                    "merge": False,
                    "templateApply": False
                }
            }
        appliancePostBySp(RestURL.SECURITY_MAPS, self.orig_smap, self.sps[2])
        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth1")
