import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_traffic_on_100_vlan_lan_with_cisco_bgp
]
class TestVlanTrafficOn100VlanLanWithCiscoBGP(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49542: Verification of data traffic over VLAN configured LAN interfaces connected to Cisco router configured with dynamic routing protocols
    author: ytan
    """
    def test_vlan_traffic_on_100_vlan_lan_with_cisco_bgp(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Configure 100 VLAN LAN interfaces on ECVA.')
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="lan0", num=self.max_vlan, start=2, appliance_name="spa")
        self.spsessions[0].execute("no cli session paging enable")

        self.vrs = createSpecificVRInfo(["autovls-vr2"])
        self.configVLANOnVR(self.vrs[0]['vr_sess'], num=self.max_vlan, start=2, interface_name="GigabitEthernet2")

        self.step.genStep(("2. Configure BGP with router id " + lab_credentials.get('ip_0013') + " with 'ebgp/ibgp' and with any peer (of the VLAN interface) on ECVA and on Cisco."))
        self.step.genInfo("Configure bgp on vr2")
        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=(lab_credentials.get('ip_1410')), asn=20)

        self.step.genInfo("Enable/Configure bgp on appliance")
        self.configBGPAppliance(self.spsessions[0], neighbor=(lab_credentials.get('ip_1411')), asn=20, router_id=(lab_credentials.get('ip_1410')), interface="lan0", metric=80)

        self.step.genStep("3. Verify the routes learned by BGP on both the ECVA and Cisco.")
        time.sleep(120)
        self.spsessions[0].execute("show bgp neighbors")

        ips_app = self.getBGPLeannedonAppliance()
        ips_vr = self.getBGPLeannedonVR()
        ips_static = self.getStaticIPsOnVR()

        self.step.genInfo("Subnet learned on appliance spa:")
        self.step.genInfo(str(ips_app))

        self.step.genInfo("Subnet learned on VR vr2:")
        self.step.genInfo(str(ips_vr))

        for ip in ips_static:
            if ip not in ips_app:
                assert_true(False, "%s is not learnt on appliance" % ip)
            else:
                self.step.genInfo("ip %s learnt on appliance" % ip)

        time.sleep(20)

        for i in range(2, self.max_vlan+2):
            ip = "10.21.%d.0/24" % i
            if ip not in ips_vr:
                self.step.genInfo("Check %s learned." % ip)
                assert_true(False, "%s is not learned on VR" % ip)

        assert_true((lab_credentials.get('ip_1409') + "/24") in ips_vr)

        vlan_id = random.randint(2, self.max_vlan+1)
        self.step.genStep("4. Configure multiple peers on ECVA and on Cisco router")
        self.vrs[0]['vr_sess'].execute("conf t")
        self.vrs[0]['vr_sess'].execute("router bgp 20")
        self.vrs[0]['vr_sess'].execute("neighbor 10.21.%d.10 remote-as 20" % vlan_id)
        self.vrs[0]['vr_sess'].execute("end")
        self.vrs[0]['vr_sess'].execute("write")
        time.sleep(20)

        """
           bgp neighbor <redacted-ip> inbound-med 70
        no bgp neighbor <redacted-ip> next-hop-self enable
           bgp neighbor <redacted-ip> remote-as 20 branch
        """
        self.spsessions[0].execute("bgp neighbor 10.21.%d.254 inbound-med 70" % vlan_id)

        if self.beyond8210:
            self.spsessions[0].execute("bgp neighbor 10.21.%d.254 remote-as 20" %  vlan_id)
            self.configRouting821(self.spsessions[0])
            self.spsessions[0].execute("bgp neighbor 10.21.%d.254 route-map route_map_bgp_inbound inbound" % vlan_id)
            self.spsessions[0].execute("bgp neighbor 10.21.%d.254 route-map route_map_bgp_outbound outbound" % vlan_id)
        else:
            self.spsessions[0].execute("bgp neighbor 10.21.%d.254 remote-as 20 branch" % vlan_id)
        self.spsessions[0].execute("wr m")
        time.sleep(100)
        is_up = False
        for i in range(100):
            is_up = False
            output = self.spsessions[0].execute("show bgp neighbors")
            lines = output.splitlines()
            for line in lines:
                if "10.21.%d.254" % vlan_id in line and "Idle" in line:
                    self.spsessions[0].execute("bgp neighbor 10.21.%d.254 disable" % vlan_id)
                    time.sleep(2)
                    self.spsessions[0].execute("bgp neighbor 10.21.%d.254 enable" % vlan_id)
                if "10.21.%d.254" % vlan_id in line and "Established" in line:
                    is_up = True
            if is_up:
                break
            else:
                time.sleep(2)

        ips_app2 = self.getBGPLeannedonAppliance(learn_from="")
        ips_vr = self.getBGPLeannedonVRLan(learn_from="10.21.%d.10" % vlan_id)

        self.step.genInfo("Subnet learned on appliance spa:")
        self.step.genInfo(str(ips_app))

        self.step.genInfo("Subnet learned on VR vr2:")
        self.step.genInfo(str(ips_vr))

        assert_true(self.network_ip+"/24" in ips_app)
        # assert_true(sorted(ips_app) == sorted(ips_app2))

        for i in range(2, self.max_vlan+2):
            ip = "10.21.%d.0/24" % i
            if ip not in ips_vr:
                assert_true(False, "%s is not learned on VR" % ip)

        assert_true((lab_credentials.get('ip_1409') + "/24") in ips_vr)

        # self.step.genStep("5. Remove the first configured peer on the appliance.")
        # self.vrs[0]['vr_sess'].execute("conf t")
        # self.vrs[0]['vr_sess'].execute("router bgp 20")
        # self.vrs[0]['vr_sess'].execute("no neighbor <redacted-ip> remote-as 20")
        # self.vrs[0]['vr_sess'].execute("end")
        # self.vrs[0]['vr_sess'].execute("write")
        #
        # self.spsessions[0].execute("no bgp neighbor <redacted-ip> ")
        # self.spsessions[0].execute("wr m")
        # time.sleep(100)

    def getBGPLeannedonVRLan(self, learn_from=(lab_credentials.get('ip_1410'))):
        ips = []
        lines = []
        lines_avail = []
        self.vrs[0]['vr_sess'].execute("term len 0")
        for i in range(20):
            output = self.vrs[0]['vr_sess'].execute("show bgp all")
            lines = output.splitlines()
            lines_avail = []
            for line in lines:
                if line.strip().startswith("* i"):
                    lines_avail.append(line)
            if len(lines_avail) >= 100:
                break
            else:
                time.sleep(5)

        for line in lines_avail:
            if line.strip().startswith("* i") and learn_from in line:
                fields = line.strip().split()
                if len(fields) > 4:
                    ips.append(fields[2])
        return ips


    def getStaticIPsOnVR(self):
        ips = []
        lines_avail = []
        self.vrs[0]['vr_sess'].execute("term len 0")

        output = self.vrs[0]['vr_sess'].execute("show ip route static")
        lines = output.splitlines()
        lines_avail = []
        for line in lines:
            if line.strip().startswith("S") and (lab_credentials.get('ip_0513')) in line:
                lines_avail.append(line)

        for line in lines_avail:
            fields = line.strip().split()
            if len(fields) > 3:
                ips.append(fields[1])
        return ips

    def getBGPLeannedonAppliance(self, learn_from=(lab_credentials.get('ip_1411'))):
        ips=[]
        lines = []
        for i in range(20):
            output = self.spsessions[0].execute("show subnet bgp")
            lines = output.splitlines()
            if len(lines) < 10:
                time.sleep(5)
                continue
            else:
                break
        for line in lines:
            if line.strip().startswith("1") and learn_from in line:
                fields = line.strip().split()
                if len(fields) > 6:
                    ips.append(fields[0])
        return ips

    def init(self):
        self.tg_names = ["autovls-tga", "autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100, start=131, appliance_name="spc"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    if appliance_name == "spa":
                        vlan_next = "10.21.%d.254" % i
                    else:
                        vlan_next = "10.21.%d.1" % i
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next if appliance_name.startswith("spa") else "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "",
                        "maxBW": {"outbound": "4000"}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo("Add total vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2] if appliance_name.startswith("spc") else self.sps[0])
        return ret

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        self.vrs = createSpecificVRInfo(["autovls-vr2"])
        self.unConfigVLANOnVR(self.vrs[0]['vr_sess'], num=100, start=2, interface_name="GigabitEthernet2")
        self.unConfigBGPVR(self.vrs[0]['vr_sess'], asn=20)
        self.unConfigBGPAppliance(self.spsessions[0])

