import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline,
    pytest.mark.test_portforwarding_dmz_ilrm_zone_base_firewall_src_ip_dest_ip,
    pytest.mark.skip()
]
class TestPortForwardingDMZILRMZoneBaseFirewallSrcIPDestIP(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-45425 - Verify DMZ with Zone based Firewall configuration.
    author: lyang
    """
    def init(self):
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[3]
        self.system_mod = 'inline'
        self.zones = ['test']
        self.spb_wan1 = self.tb_para['SP4_APPIP']

    def before(self):
        # system mode: bridge, inline
        sys_info = getSystemInfo(self.spsessions[self.sps_num])
        if self.system_mod not in sys_info['System Mode']:
            self.changeApplianceMode(sps_num=self.sps_num, tgsession=self.tgsession, dest_mode=self.system_mod)
        else:
            self.configureTG()
        # self.tg_ip is set after config TG
        self.tg_ip = self.tgsession.execute(
            "ip addr show eth2 |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'")
        self.port_configuration = [
            {
                "srcSubnet": ("0.0.0.0/0"),
                "destSubnet": "%s/32" % self.tg_ip,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]
        self.__enableOverlayManager()
        self.__delSecurityPolicies()
        self.__delZones()
        self.__addZones(self.zones)

    def __enableOverlayManager(self):
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, {'enable': True})

    def __addZones(self, zones):
        zones_dict = {}
        for i, zone in enumerate(zones):
            zones_dict[str(i+1)] = {'name': zone}
        postGmsRestSession(GmsRestURL.ZONES, zones_dict)

    def __addSecurityPolicies(self, action=["deny", "deny"]):
        self.step.genInfo("Add security policies")
        smap = {"data":
            {
                "map1": {
                    "0_0": {
                        "self": "1_0",
                        "prio": {
                            "10": {
                                "match": {
                                    "acl": ""
                                },
                                "self": 10,
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable"
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "%s" % action[0]
                                }
                            },
                            "65535": {
                                "match": {
                                    "acl": ""
                                },
                                "self": 65535,
                                "misc": {
                                    "rule": "enable",
                                    "logging": "disable"
                                },
                                "comment": "",
                                "gms_marked": False,
                                "set": {
                                    "action": "%s" % action[0]
                                }
                            }
                        }
                    }
                }
            },
            "options": {"merge": False, "templateApply": False}}
        appliancePostBySp(RestURL.SECURITY_MAPS, smap, self.sps[2])

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        '''
            1. Configuration of zones should be successful.
            2. Configuration of DMZ should be successful.
            3. Traffic matching DMZ rule should fail.
            4. Configuration of security policies should be successful.
            5. Traffic matching DMZ rule should be successful.
            6. DMZ and security policy should be preserved after FW mode change.
            7. Traffic matching DMZ rule should be successful.
            8. Deletion of configured allow security policy between lan and wan zones should be successful and only default deny policy should remain.
            9. Traffic matching DMZ rule should fail.
        '''
        self.before()
        self.configure_security_mode(sps_num=self.sps_num)
        self.step.genStep("Configure the Inbound Port Forwarding Rules to forward %s traffic to port %d on tgb" % (
            self.prot, self.port))
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration)
        time.sleep(60)
        self.configure_interface_zone(ip=self.spb_wan1, zone_id='1')
        time.sleep(20)
        self.verifyFlows(expect=0)
        self.__addSecurityPolicies(action=["deny", "deny"])
        time.sleep(30)
        self.verifyFlows(expect=1)
        self.verifyFlowDetails(port=self.port, protocol=self.prot)
        self.security_mode = self.security_modes[2]
        self.configure_security_mode(sps_num=self.sps_num)
        self.verifyFlows(expect=1)
        self.verifyFlowDetails(port=self.port, protocol=self.prot)
        self.__delSecurityPolicies()
        time.sleep(20)
        self.verifyFlows(expect=0)
        self.after()

    def configure_interface_zone(self, ip, zone_id=0):
        self.step.genInfo("Configure sp2 wan1 interface zone.")
        self.spsessions[2].execute("system router rtr4 ip %s zone %s" % (ip, zone_id))

    def verifyFlows(self, expect):
        if self.security_mode == 1:
            # Client should not access servers on lan side with hardened security mode
            self.step.genStep("Verify that traffic should not reaches iperf %s server" % self.prot)
            self.sendTrafficAndVerifyFlowsCount(expect=0)
        if expect > 1:
            self.step.genStep("Verify that traffic reaches iperf %s server" % self.prot)
        else:
            self.step.genStep("Verify that traffic should not reaches iperf %s server" % self.prot)
        self.sendTrafficAndVerifyFlowsCount(expect=expect)

    def __delZones(self):
        postGmsRestSession(GmsRestURL.ZONES, {})

    def __delSecurityPolicies(self):
        smap = {"data": {
            "map1": {
            }},
            "options": {
                "merge": False,
                "templateApply": False
            }
        }
        appliancePostBySp(RestURL.SECURITY_MAPS, smap, self.sps[2])

    def tearDown_Case(self):
        self.step.genStep("Stop traffic from WanEm")
        self.wanemsession.execute("killall iperf")
        self.tgsession.execute('killall iperf')
        self.spsessions[self.sps_num].execute('active-flows reset-all')
        self.step.genStep("Delete security policies for each appliance.")
        self.__delSecurityPolicies()
        self.step.genStep("Delete zones.")
        self.__delZones()
        time.sleep(20)

    def test_portforwarding_dmz_ilrm_zone_base_firewall_src_ip_dest_ip(self):
        self.systemInboundPortForwardingDMZTemp()
