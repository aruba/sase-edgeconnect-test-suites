import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

from conftest import assert_true, assert_false

pytestmark = [
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.vxoa_ddos_icsa_rssp,
    pytest.mark.test_56_verify_smtp_smtps_ports_and_nondefaultport_in_app_def_with_ddos_enable
]
class Test56VerifySmtpSmtpsPortsAndnondefaultportDdosEnable(Systemvxoaicsaddos,TestCase):
    """
    VXOA-xxxxx     verify smtp,smtps ports and non default port in flow details defined in application definition while ddos enabled in appliance and firewall protection
                    profile configuration

    Category/group:     security
    Feature:            DDOS/ICSA
    CFD:                NA
    Supported version:  NA
    Steps:
    1. configure overlay and firewall protection profile in gms and enable ddos in appliance ecva and ecvb
    2. send smtps traffic from TGA to TGB on default port 465 and verify application is identified in flow
    3. configure smtp application on different port and add app definition for same
    4. send smtp traffic on non default port from TGA to TGB
    5. Verify application is identified in flow details
    6. Delete app definition defined on non default port on gms and verify the application is not identified in the http flow
    """

    def init(self):
        self.zone_name = "Default"
        self.seg_name = "Default"
        self.profile_name = "custom_threshold"
        self.security_settings = "3_way"
        self.preset_threshold_type = "custom"
        self.tga_eth1_ip = self.getIntfIP(sess= self.tg_ses[0],intf="eth1",cli_type='tgcli')
        self.overlay_name = "custom"
        self.min_max_action = copy.deepcopy(self.drive_data['min_max_action'])
        self.classification = copy.deepcopy(self.drive_data['classification'])
        self.metric = copy.deepcopy(self.drive_data['metric'])
        self.protocol = copy.deepcopy(self.drive_data['protocol'])
        self.src_ip = self.testbed_params["TG2_DPIP"]
        self.dst_ip = self.testbed_params["TG1_DPIP"]
        self.new_remote_server_ip = self.testbed_params["TG5_DPIP"]
        self.nepks=[self.nepk_list[0],self.nepk_list[1]]
        self.proto = 'udp'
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

    def test_56_verify_smtp_smtps_ports_and_nondefaultport_in_app_def_with_ddos_enable(self):
        self.app_definition_type = self.drive_data['app_definition_type'][1]
        self.port = '252'
        self.protocol = 6
        self.protocol_name = "test_smtp_protocol_changname"
        self.protocol_desc = "test_smtp_protocol_changenotes"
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
        self.step.genStep("Verify smtps port 465 in app definition")
        self.tg_ses[0].sendline("curl smtp://{}:{} -v\n".format(self.testbed_params["TG2_DPIP"], "465"))
        self.step.genStep("Verify dns port 465 in app definition")
        time.sleep(5)
        flowdetails=self.getFlowDetailRest(self.testbed_params["TG1_DPIP"],self.testbed_params["TG2_DPIP"],"465",self.sps[0])
        logger.info(flowdetails)
        self.step.genStep('verify Application in flow: expected: %s, actual: %s' % ("Smtps",flowdetails["General"]["Route"]["Application"]))
        assert_true("Smtps" in flowdetails["General"]["Route"]["Application"])
        assert_true(self.overlay_name in flowdetails["General"]["Route"]["Overlay"])
        assert_true("Yes" in flowdetails["General"]["Firewall Protection"]["DoS Monitored"])
        self.step.genStep('verify Tx Action in flow: expected: %s, actual: %s' % ("No errors",flowdetails["General"]["Firewall Protection"]["Error Codes"]))
        assert_true("No errors" in flowdetails["General"]["Firewall Protection"]["Error Codes"])
        self.tg_ses[0].sendcontrol('z')
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        # self.step.genStep("Verify smtp default ports 25,2525,3535,587")
        # self.port_list=['25','2525','3535','587']
        # self.smtp_client(port=self.port,dst_ip=self.testbed_params["TG2_DPIP"],lst=self.port_list)
        # time.sleep(2)
        # for prt in self.port_list:
        #     self.step.genStep("Verify smtp default ports {}".format(prt))
        #     flowdetails=self.getFlowDetailRest(self.testbed_params["TG1_DPIP"],self.testbed_params["TG2_DPIP"],prt,self.sps[0])
        #     logger.info(flowdetails)
        #     assert_false("Smtp" in flowdetails["General"]["Route"]["Application First Pkt"])
        #     assert_true("Yes" in flowdetails["General"]["Firewall Protection"]["DoS Monitored"])
        #     assert_true("No errors" in flowdetails["General"]["Firewall Protection"]["Error Codes"])
        self.step.genStep("Verify smtp port 252 in app definition")
        postGmsRestSession(GmsRestURL.FLOW_RESET % (self.nepk_list[0]), {"spIds": [0]})
        self.add_app_def(self.port, self.protocol,protocol_name=self.protocol_name, protocol_desc=self.protocol_desc,action="add")
        time.sleep(60)
        self.smtp_client(port=self.port,dst_ip=self.testbed_params["TG2_DPIP"])
        time.sleep(2)
        flowdetails=self.getFlowDetailRest(self.testbed_params["TG1_DPIP"],self.testbed_params["TG2_DPIP"],self.port,self.sps[0])
        logger.info(flowdetails)
        self.step.genStep('verify Application in flow: expected: %s, actual: %s' % (self.protocol_name,flowdetails["General"]["Route"]["Application First Pkt"]))
        assert_true(self.protocol_name in flowdetails["General"]["Route"]["Application First Pkt"])
        assert_true(self.overlay_name in flowdetails["General"]["Route"]["Overlay"])
        assert_true("Yes" in flowdetails["General"]["Firewall Protection"]["DoS Monitored"])
        self.step.genStep('verify Tx Action in flow: expected: %s, actual: %s' % ("No errors",flowdetails["General"]["Firewall Protection"]["Error Codes"]))
        assert_true("No errors" in flowdetails["General"]["Firewall Protection"]["Error Codes"])
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        postGmsRestSession(GmsRestURL.FLOW_RESET % (self.nepk_list[0]), {"spIds": [0]})
        self.step.genStep("Verify smtp port after deleting 45008 in app definition")
        self.add_app_def(self.port, self.protocol, protocol_name=None,protocol_desc=None,action="delete")
        time.sleep(300)
        self.smtp_client(port=self.port,dst_ip=self.testbed_params["TG2_DPIP"])
        time.sleep(10)
        flowdetails=self.getFlowDetailRest(self.testbed_params["TG1_DPIP"],self.testbed_params["TG2_DPIP"],self.port,self.sps[0])
        logger.info(flowdetails)
        self.step.genStep('verify Application in flow: expected: %s, actual: %s' % ("Smtp",flowdetails["General"]["Route"]["Application First Pkt"]))
        assert_false(self.protocol_name in flowdetails["General"]["Route"]["Application First Pkt"])
        assert_true("Yes" in flowdetails["General"]["Firewall Protection"]["DoS Monitored"])
        self.step.genStep('verify Tx Action in flow: expected: %s, actual: %s' % ("No errors",flowdetails["General"]["Firewall Protection"]["Error Codes"]))
        assert_true("No errors" in flowdetails["General"]["Firewall Protection"]["Error Codes"])

    def add_app_def(self,port,protocol,protocol_name=None,protocol_desc=None,action=None):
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
        if action=="add":
            postGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol), port_protocol_data)
        elif action=="delete":
            deleteGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (self.port, self.protocol))


    def smtp_client(self,port=25,dst_ip=None,lst=None):
        if lst:
            for prt in lst:
                logger.info("tg traffic verification")
                self.tg_ses[0].sendline("curl smtp://{}:{} -v\n".format(dst_ip, prt))
                time.sleep(2)
                self.tg_ses[0].sendcontrol('z')
        else:
            logger.info("tg traffic verification")
            self.tg_ses[0].sendline("curl smtp://{}:{} -v\n".format(dst_ip,port))
            time.sleep(2)
            self.tg_ses[0].sendcontrol('z')

    def tearDown(self):
        self.step.genStep("TearDown started")
        self.step.genStep("Abort traffic in tg's")
        self.tg_ses[1].execute("pkill curl")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        for tg in self.tg_ses:
            self.ping_iperf_abort(src_tg=tg)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
