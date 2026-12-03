import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.Automated,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_51_verify_firewall_protection_with_port_scanning_tools
]
class Test_51_Verify_Firewall_Protection_With_Port_Scanning_Tools(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_51_Verify_Firewall_Protection_With_Port_Scanning_Tools
    author: <redacted>
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify FPP funtionality with port scanning flows.
    Steps:
    1. Configure FPP
    2. Start port scanning on TG's - tgb
    3. Verfiy that these flows are also DDOS monitored
    Testcase Covered:
    1. Verify firewall protection profile with port scan tools..
    """
    def init(self):
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.zone_name = "Default"
        self.seg_name = "Default"
        self.profile_name = "custom_threshold"
        self.security_settings="3_way"
        self.preset_threshold_type = "custom"
        self.testbed_params = unittest_globals.UnitTestGlobals.getTestbed().testbed['parameters']
        self.tga_eth1_ip = self.getIntfIP(sess= self.tg_ses[0],intf="eth1",cli_type='tgcli')
        self.ol_name = "custom_threshold"
        self.min_max_action = copy.deepcopy(self.drive_data['min_max_action'])
        self.classification = copy.deepcopy(self.drive_data['classification'])
        self.metric = copy.deepcopy(self.drive_data['metric'])
        self.protocol = copy.deepcopy(self.drive_data['protocol'])
        self.src_ip = self.testbed_params["TG2_DPIP"]
        self.dst_ip = self.testbed_params["TG1_DPIP"]
        self.tid = {
                "0": {
                    "self": 0,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "log",
                    "max_value": 0,
                    "max_value_percent": 2,
                    "metric": "new-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 1,
                    "protocol": "tcp"
                },
                "1": {
                    "self": 1,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 0.1,
                    "metric": "new-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 0.05,
                    "protocol": "udp"
                },
                "2": {
                    "self": 2,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "log",
                    "max_value": 0,
                    "max_value_percent": 1.399999976158142,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.8999999761581421,
                    "protocol": "icmp"
                },
                "3": {
                    "self": 3,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 50,
                    "metric": "concurrent-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 25,
                    "protocol": "ip"
                },
                "4": {
                    "self": 4,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "log",
                    "max_value": 0,
                    "max_value_percent": 1.109976158142,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.599999761581421,
                    "protocol": "all"
                }
            }
        self.proto = 'udp'
        pass

    def before(self):
        self.ecva_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.ecva_orig_deploymentjson = copy.deepcopy(self.ecva_json_data)
        self.step.genInfo(str(self.ecva_json_data))
        self.ecvb_json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.ecvb_orig_deploymentjson = copy.deepcopy(self.ecvb_json_data)
        self.step.genInfo(str(self.ecvb_json_data))
        tunnel_sps = [self.spsessions[0],self.spsessions[1]]
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['sp0_sp1', self.sp0_wan0_ip, self.sp1_wan0_ip, 0],
            ['sp1_sp0', self.sp1_wan0_ip, self.sp0_wan0_ip, 1]
        ]
        self.configTunnels(tunnel_sps,'udp')
        pass

    def test_51_verify_firewall_protection_with_port_scanning_tools(self):
        self.init()
        self.before()
        self.nepk_list = self.getAllApplianceID()
        self.step.genInfo("Get Zone Id's for ")
        zone_id = self.get_seg_zone_id(zone_name=self.zone_name, seg_name=self.seg_name)
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        protection_profile = {
            "profileMaps": [],
            "profiles": []
        }
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], protection_profile)
        self.step.genInfo("Configure a protection profile with custom threshold enabled")
        profile_maps = [[zone_id, self.profile_name]]

        self.step.genInfo("======================================================================================================================")
        self.step.genInfo("Verify custom zone level fps for UDP protocol threshold with min action as rapid ageing and max action as drop excess.")
        self.step.genInfo("======================================================================================================================")

        self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=self.nepk_list[0],
                                             profile_name=self.profile_name, profile_maps=profile_maps, ZoneId=zone_id,
                                             preset_threshold_type=self.preset_threshold_type, tid = self.tid)
        self.spsessions[0].execute("clear ddos stats")
        self.spsessions[0].execute("config terminal")
        self.spsessions[0].execute("ddos enable")
        self.step.genStep("Reset flows in appliances")
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid)
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")

        data=self.tg_ses[0].execute("ss -lntu")

        pattern = re.compile(r'\b(?:udp|tcp)\s+LISTEN\s+\d+\s+\d+\s+(?:\S+:)?(\d+)')
        matches = pattern.findall(data)

        open_ports = list(set(matches))  # Removing duplicates
        print("Open ports:", open_ports)
        #ps_port = random.choice(open_ports)

        self.step.genStep("Start port scan in tgb")
        self.tg_ses[1].execute("nmap -v -A -sV %s &" % self.dst_ip)

        time.sleep(90)
        self.flowdetails = {}
        for i in range (0,5):
            if self.flowdetails == {}:
                ps_port = random.choice(open_ports)
                self.flowdetails = self.getFlowDetailRest(self.src_ip, self.dst_ip, ps_port, self.sps[0])
            else:
                break
        assert_equal(self.flowdetails['General']['Firewall Protection']['DoS Monitored'], 'Yes')
        assert_equal(self.flowdetails['General']['Route']['Rx Action'], 'sp0_sp1')
        self.step.genInfo("Verified port scanning flows")

        self.tg_ses[1].execute('pkill nmap')
        self.spsessions[0].execute("clear ddos stats")


    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            deleteTunnel(self.spsessions)
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.ecva_orig_deploymentjson)
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.ecva_orig_deploymentjson,self.sps[0])
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.ecvb_orig_deploymentjson, self.sps[1])
            self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
            pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
            pp_json['profiles'] = []
            pp_json['profileMaps'] = []
            postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)












