import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.vxoa_ddos_icsa_rssp,
    pytest.mark.test_58_verify_telnet_port23_in_app_def_with_ddos_enable
]
class Test58VerifyTelnetPort23DdosEnable(Systemvxoaicsaddos,TestCase):
    """
    VXOA-xxxxx     verify telnet ports and non default port in flow details defined in application definition while ddos enabled in appliance and firewall protection
                    profile configuration

    Category/group:     security
    Feature:            DDOS/ICSA
    CFD:                NA
    Supported version:  NA
    Steps:
    1. configure overlay and firewall protection profile in gms and enable ddos in appliance ecvb and ecva
    2. send telnet traffic from TGB to TGA on default port 21 and verify application is identified in flow
    3. configure telnet application on different port on 9895 and add app definition for same
    4. send telnet traffic on port 44211 from TGB to TGA
    5. Verify application is identified in flow details
    6. Delete app definition defined on port 9895 on gms and verify the application is not identified in the ftp flow
    """
    def init(self):
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.zone_name = "Default"
        self.seg_name = "Default"
        self.profile_name = "custom_threshold"
        self.security_settings = "3_way"
        self.preset_threshold_type = "custom"
        self.tga_eth1_ip = self.getIntfIP(sess= self.tg_ses[0],intf="eth1",cli_type='tgcli')
        self.overlay_name= "custom"
        self.min_max_action = copy.deepcopy(self.drive_data['min_max_action'])
        self.classification = copy.deepcopy(self.drive_data['classification'])
        self.metric = copy.deepcopy(self.drive_data['metric'])
        self.protocol = copy.deepcopy(self.drive_data['protocol'])
        self.src_ip = self.testbed_params["TG2_DPIP"]
        self.dst_ip = self.testbed_params["TG1_DPIP"]
        self.new_remote_server_ip = self.testbed_params["TG5_DPIP"]
        self.nepks = [self.nepk_list[0], self.nepk_list[1]]
        self.proto = 'tcp'
        self.ssh_port = '22'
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

    def test_58_verify_telnet_port23_in_app_def_with_ddos_enable(self):
        self.app_definition_type = self.drive_data['app_definition_type'][2]
        self.port = '9895'
        self.protocol = 6
        self.protocol_name = "test_ip_protocol_changname"
        self.protocol_desc = "test_ip_protocol_changenotes"
        self.configure_firewall_protection_profile()
        self.configLocalSubnetsSharing()
        self.step.genStep("Configure overlay")
        self.addOverlays()
        self.overlay_id = self.gmsrest.get_overlay_id(self.overlay_name)
        self.gmsrest.addApplyOverlays(nepk=self.nepks, overlayid=self.overlay_id)
        time.sleep(60)
        self.step.genStep("Verify 1 tunnels are applied by overlay on spa.")
        self.verifyTunnelsUpCount(self.spsessions[0], max_tun=1, loops=60, interval=15)
        self.step.genStep("Overlay is configured and Tunnels are Up")
        self.step.genStep("enable ddos in ecva and ecvb")
        status=self.enable_ddos(self.spsessions)
        assert_true(status)
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        logger.info("tg traffic verification")
        cmd="telnet "+self.testbed_params["TG1_DPIP"]+"\n"
        self.tg_ses[1].sendline(cmd)
        self.tg_ses[1].expect("offshore9-tga login: ")
        self.tg_ses[1].sendline("root\n")
        self.tg_ses[1].expect("Password: ")
        self.tg_ses[1].sendline(lab_credentials.get('root_password') + "\n")
        self.tg_ses[1].sendline("ls\n")
        self.step.genStep("Verify telnet port 23 in app definition")
        flowdetails=self.getFlowDetailRest(self.testbed_params["TG2_DPIP"],self.testbed_params["TG1_DPIP"],"23",self.sps[0])
        logger.info("flow details output")
        logger.info(flowdetails)
        self.step.genStep('verify Application in flow: expected: %s, actual: %s' % ("Telnet (dpi)",flowdetails["General"]["Route"]["Application First Pkt"]))
        assert_true("Telnet (dpi)" in flowdetails["General"]["Route"]["Application First Pkt"])
        assert_true(self.overlay_name in flowdetails["General"]["Route"]["Overlay"])
        assert_true("Yes" in flowdetails["General"]["Firewall Protection"]["DoS Monitored"])
        self.step.genStep('verify ddos erros in flow: expected: %s, actual: %s' % ("No errors", flowdetails["General"]["Firewall Protection"]["Error Codes"]))
        assert_true("No errors" in flowdetails["General"]["Firewall Protection"]["Error Codes"])
        self.tg_ses[1].sendline("exit\n")
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        self.step.genStep("Change the optional field for IP Protocol like name, notes...")
        self.add_app_def(self.port, self.protocol,protocol_name=self.protocol_name, protocol_desc=self.protocol_desc,action="add")
        time.sleep(60)
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        logger.info("tg traffic verification with non default port")
        cmd="telnet "+self.testbed_params["TG1_DPIP"]+" "+self.port
        self.tg_ses[1].sendline(cmd)
        self.step.genStep("Verify telnet port non defualt port in app definition")
        flowdetails=self.getFlowDetailRest(self.testbed_params["TG2_DPIP"],self.testbed_params["TG1_DPIP"],self.port,self.sps[0])
        logger.info(flowdetails)
        self.step.genStep('verify Application in flow: expected: %s, actual: %s' % (self.protocol_name,flowdetails["General"]["Route"]["Application First Pkt"]))
        assert_true(self.protocol_name in flowdetails["General"]["Route"]["Application First Pkt"])
        assert_true(self.overlay_name in flowdetails["General"]["Route"]["Overlay"])
        assert_true("Yes" in flowdetails["General"]["Firewall Protection"]["DoS Monitored"])
        self.step.genStep('verify ddos erros in flow: expected: %s, actual: %s' % ("No errors", flowdetails["General"]["Firewall Protection"]["Error Codes"]))
        assert_true("No errors" in flowdetails["General"]["Firewall Protection"]["Error Codes"])
        self.step.genStep("Change the optional field for IP Protocol like name, notes...")
        self.add_app_def(self.port, self.protocol, protocol_name=None, protocol_desc=None, action="delete")
        time.sleep(300)
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        logger.info("tg traffic verification with non default port")
        cmd="telnet "+self.testbed_params["TG1_DPIP"]+" "+self.port
        self.tg_ses[1].sendline(cmd)
        time.sleep(2)
        self.step.genStep("Verify telnet port non defualt port in app definition")
        flowdetails=self.getFlowDetailRest(self.testbed_params["TG2_DPIP"],self.testbed_params["TG1_DPIP"],self.port,self.sps[0])
        logger.info(flowdetails)
        self.step.genStep('verify Application in flow: expected: %s, actual: %s' % ("Telnet",flowdetails["General"]["Route"]["Application First Pkt"]))
        assert_false(self.protocol_name in flowdetails["General"]["Route"]["Application First Pkt"])
        assert_true(self.overlay_name in flowdetails["General"]["Route"]["Overlay"])
        assert_true("Yes" in flowdetails["General"]["Firewall Protection"]["DoS Monitored"])
        self.step.genStep('verify ddos erros in flow: expected: %s, actual: %s' % ("No errors", flowdetails["General"]["Firewall Protection"]["Error Codes"]))
        assert_true("No errors" in flowdetails["General"]["Firewall Protection"]["Error Codes"])


    def add_app_def(self, port, protocol, protocol_name=None, protocol_desc=None, action=None):
        self.step.genStep("add app definition for  protocols with different port numbers..")
        port_protocol_data = {
            "port": port,
            "protocol": protocol,
            "name": protocol_name,
            "description": protocol_desc,
            "priority": 50,
            "disabled": False,
            "monitor": False,
            "appType": 2
        }
        if action == "add":
            postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol),port_protocol_data)
        elif action == "delete":
            deleteGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol))

    def tearDown(self):
        self.step.genStep("TearDown started")
        self.step.genStep("Abort traffic in tg's")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        for tg in self.tg_ses:
            self.ping_iperf_abort(src_tg=tg)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
