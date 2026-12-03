import pytest
import copy

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time

pytestmark = [
    pytest.mark.vxoa_ddos_icsa_mini,
    pytest.mark.vxoa_ddos_icsa,
    pytest.mark.test_42_verify_firewall_logging_with_remote_receiver
]
class Test_42_Verify_Firewall_Logging_With_Remote_Receiver(Systemvxoaicsaddos,TestCase):
    """
    VXOA-00XX: Test_32_Verify_Firewall_Logging
    author: <redacted>
    Categiry/Group: vxoa_ddos_icsa
    Feature: Firewall Protection Profile
    Supported version: <redacted-ip>
    Description: Verify FPP configurations changes and events are logged in remote server
    Steps:
    1. Configure FPP
    2. Configure remote log server on TG's
    3. Configure log settings on appliance
    4. Send traffic nd verify the logs on remote server
    Testcase Covered:
    1. Verify flow log and firewall log are exported to remote log receiver.
    2. Verify flow log and firewall log are exported to more than one remote log receiver.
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
        self.new_remote_server_ip = self.testbed_params["TG5_DPIP"]
        self.tid = {
                "0": {
                    "self": 0,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "aggressive-ageing",
                    "max_value": 0,
                    "max_value_percent": 5,
                    "metric": "concurrent-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 1,
                    "protocol": "tcp"
                },
                "1": {
                    "self": 1,
                    "classification": "source-ip",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 0.1,
                    "metric": "embryonic-flows",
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
                    "max_value_percent": 0.000939999976158142,
                    "metric": "embryonic-flows",
                    "min_action": "log",
                    "min_value": 0,
                    "min_value_percent": 0.000599999976158142,
                    "protocol": "icmp"
                },
                "3": {
                    "self": 3,
                    "classification": "aggregate",
                    "enable": True,
                    "is_custom_type": True,
                    "max_action": "drop-excess",
                    "max_value": 0,
                    "max_value_percent": 0.00399999976158142,
                    "metric": "concurrent-flows",
                    "min_action": "aggressive-ageing",
                    "min_value": 0,
                    "min_value_percent": 0.000399999976158142,
                    "protocol": "ip"
                },
                "4": {
                    "self": 4,
                    "classification": "source-ip",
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
        self.proto= "tcp"
        #TGA is the remote log receiver, enable rsyslog and configure rsyslog.conf file
        self.remote_logging = [{
            "ip": self.dst_ip,
            "self": {
                "fac": "all",
                "min_severity": self.drive_data['logging_severity_level'][7],
                "port": self.drive_data['tcp_ports'][0],
                "protocol": self.drive_data['log_protocol'][1],
                "sslCert": None,
                "sslCertState": None,
                "verifyServerCertificate": False
            }
        }]
        pass

    def before(self):
        pass

    def test_42_verify_firewall_logging_with_remote_receiver(self):
        self.init()
        self.cleanup_overlays()
        self.step.genStep("Configure overlay")
        self.configInterfaceLabel()
        self.configOverlayManagerProperties()
        self.configACL()
        self.createOverlay()
        self.step.genStep("Overlay is configured and Tunnels are Up")
        self.nepk_list = self.getAllApplianceID()
        self.step.genInfo("Get Zone Id's for ")

        self.step.genStep("Configure Remote logging")
        mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.sps[0])
        mgmt_json_data['syslogd']['srcinf'] = "any"
        time.sleep(10)
        ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.sps[0])

        remote_logging_sp = applianceGetBySp(RestURL.LOGGING_REMOTE, self.sps[0])
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, self.sps[0])
        time.sleep(5)
        remote_logging_config = applianceGetBySp(RestURL.LOGGING_REMOTE, self.sps[0])
        self.step.genInfo(remote_logging_config)

        self.configPortOnServer(protocol="tcp", sess=self.tg_ses[0], port=self.drive_data['tcp_ports'][0])


        zone_id = self.get_seg_zone_id(zone_name=self.zone_name, seg_name=self.seg_name)
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        protection_profile = {
            "profileMaps": [],
            "profiles": []
        }
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], protection_profile)
        self.step.genInfo("Configure a protection profile with custom threshold enabled")
        profile_maps = [[zone_id, self.profile_name]]
        self.add_firewall_protection_profile(security_settings=self.security_settings, sp_nepk=self.nepk_list[0],
                                             profile_name=self.profile_name, profile_maps=profile_maps, ZoneId=zone_id,
                                             preset_threshold_type=self.preset_threshold_type, tid = self.tid)

        self.step.genInfo("Send TCP traffic")
        self.proto = 'tcp'
        self.tid_list = []
        all_th_action = self.get_min_max_action_list(proto=self.proto, tid=self.tid)
        self.step.genStep("Reset flows in appliances")
        for sp in self.spsessions:
            sp.execute("active-flows reset-all")
        self.spsessions[0].execute("clear denylist all")
        self.clear_config(tg=self.tg_ses[1], sess=self.spsessions[0])
        self.send_ping_or_tcp_or_udp(src_ip=self.src_ip, tg=self.tg_ses[1], dst_ip=self.dst_ip,
                                     t_type="flood", proto=self.proto, dst_port="80")
        self.spsessions[0].execute("clear denylist all")
        self.verify_threshold_stats(sess=self.spsessions[0], zone_name=self.zone_name, seg_name=self.seg_name,
                                    all_th_action=all_th_action,skip_wait=True, verify_all=False, src_ip=self.src_ip)

        self.verify_firewall_log(sess=self.spsessions[0], src_ip=self.src_ip)
        self.tg_ses[0].execute('service rsyslog restart')
        time.sleep(60)
        self.verifylogging(session=self.tg_ses[0])

        self.flowdetails = self.getFlowDetailRest(src_ip=self.sp0_lan0_ip, dst_ip=self.testbed_params["TG1_DPIP"], port='333', sp=self.sps[0])
        assert_equal(self.flowdetails['General']['Firewall Protection']['DoS Monitored'],'Yes')

        self.step.genInfo('======================================================================')
        self.step.genStep("TC: Configure multiple remote receiver")
        self.step.genInfo('======================================================================')
        self.new_remote_server = {
            "ip": self.new_remote_server_ip,
            "self": {
                "fac": "all",
                "min_severity": self.drive_data['logging_severity_level'][7],
                "port": self.drive_data['tcp_ports'][0],
                "protocol": self.drive_data['log_protocol'][1],
                "sslCert": None,
                "sslCertState": None,
                "verifyServerCertificate": False
            }
        }
        self.remote_logging.append(self.new_remote_server)

        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, self.sps[0])
        time.sleep(5)
        remote_logging_config = applianceGetBySp(RestURL.LOGGING_REMOTE, self.sps[0])
        self.step.genInfo(remote_logging_config)

        self.configPortOnServer(protocol="tcp", sess=self.tg_ses[3], port=self.drive_data['tcp_ports'][0])
        self.tg_ses[3].execute('service rsyslog restart')
        time.sleep(60)
        self.verifylogging(session=self.tg_ses[3])
        self.flowdetails = self.getFlowDetailRest(src_ip=self.sp0_lan0_ip, dst_ip=self.new_remote_server_ip,
                                                  port='333', sp=self.sps[0])
        assert_equal(self.flowdetails['General']['Firewall Protection']['DoS Monitored'], 'Yes')

        self.cleanup_overlays()
        self.step.genInfo('======================================================================')
        self.step.genStep("TC: Verify firewall protection profile with Syslog mgmt service")
        self.step.genInfo('======================================================================')

        self.new_remote_server2 = {
            "ip": self.wanem1_eth1,
            "self": {
                "fac": "all",
                "min_severity": self.drive_data['logging_severity_level'][7],
                "port": self.drive_data['tcp_ports'][0],
                "protocol": self.drive_data['log_protocol'][1],
                "sslCert": None,
                "sslCertState": None,
                "verifyServerCertificate": False
            }
        }
        self.remote_logging.append(self.new_remote_server2)

        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, self.sps[0])
        time.sleep(5)
        remote_logging_config = applianceGetBySp(RestURL.LOGGING_REMOTE, self.sps[0])
        self.step.genInfo(remote_logging_config)

        mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.sps[0])
        mgmt_json_data['syslogd']['srcinf'] = "wan0"
        time.sleep(10)
        ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.sps[0])

        self.configPortOnServer(protocol="tcp", sess=self.wanem1_sess, port=self.drive_data['tcp_ports'][0])
        self.tg_ses[1].execute('service rsyslog restart')
        time.sleep(60)
        self.verifylogging(session=self.wanem1_sess)

        self.flowdetails = self.getFlowDetailRest(src_ip=self.sp0_wan0_ip, dst_ip=self.wanem1_eth1,
                                                  port='333', sp=self.sps[0])
        assert_equal(self.flowdetails['General']['Firewall Protection']['DoS Monitored'], 'Yes')


        end_time = int(time.time())
        start_time = end_time - 3600

        et = int(str(end_time).ljust(13, '0'))
        st = int(str(start_time).ljust(13, '0'))

        audit_log = getGmsRestSession(GmsRestURL.ACTION_LIMITED_NEW1 %( st,et,et) )
        pass_flag = 0
        for log in audit_log:
            if 'Modifying /security/ddos/protectionProfile on appliance' in log['result']:
                self.step.genInfo("Verified Configuration changes of firewall protection profile logs")
                pass_flag = 1
        assert_true(pass_flag)
        self.tg_ses[1].execute('pkill hping3')
        self.spsessions[0].execute("clear ddos stats")
        self.spsessions[0].execute("clear denylist all")

    def tearDown(self):
        self.remote_logging = []
        appliancePostBySp(RestURL.LOGGING_REMOTE, self.remote_logging, self.sps[0])
        time.sleep(5)
        remote_logging_config = applianceGetBySp(RestURL.LOGGING_REMOTE, self.sps[0])
        self.step.genInfo(remote_logging_config)

        mgmt_json_data = applianceGetBySp(RestURL.MANAGEMENT_SERVICES, self.sps[0])
        mgmt_json_data['syslogd']['srcinf'] = "any"
        time.sleep(10)
        ret = appliancePostBySp(RestURL.MANAGEMENT_SERVICES, mgmt_json_data, self.sps[0])

        self.step.genStep("TearDown started")
        self.step.genInfo("Remove all existing profiles on ECVA i.e %s" % self.sps[0]['name'])
        pp_json = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])
        pp_json['profiles'] = []
        pp_json['profileMaps'] = []
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], pp_json)

