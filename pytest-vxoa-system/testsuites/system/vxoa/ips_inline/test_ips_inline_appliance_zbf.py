import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_appliance_zbf
]
class TestIpsInlineApplianceZbf(SystemVxoaIDSIPSTemp, TestCase):
    """
    Configure in ips inline mode Enable inspection of flows in ZBF in default zone in appliance anf verify traffic
    Disable inspection of flows in ZBF in default zone in appliance and verify traffic
    VXOA-XXXXX 
    author: lab_user
    Steps:
      1. Set IDS/IPS mode to "IPS Inline"
      2. Apply default signature profile to appliances
      3. Verify that IDS/IPS mode is actually set to "IPS Inline"
      4. Verify appliances' signature profile
      5. Add security policy entry on sp1 for src_zone="Default", dst_zone="Default" and action set to "inspect"
      6. Enable inspection of flows in ZBF in default zone in appliance
      7. Send internet traffic and verify flow field "IPS Mode" value is "Strict"
      8. Send sdwan traffic and verify flow filed "IDS Inspection" value is "Strict"
      9. Disable inspection of flows in ZBF in default zone in appliance
     10. Send internet traffic and verify flow field "Action" value is "Allow"
     11. Send sdwan traffic and verify flow filed "Action" value is "Allow"
    """

    def init(self):
        pass

    def test_ips_inline_appliance_zbf(self):
        self.apply_ids_ips(mode='ips_inline')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ips_inline')
        self.verify_appliance_signature_profile(profile="Default")
        self.step.genStep("Enable inspection of flows in ZBF in default zone in appliance")
        sec_data = {
              "data": {
                "map1": {
                  "0_0": {
                    "prio": {
                      "10": {
                        "match": {
                          "acl": ""
                        },
                        "misc": {
                          "rule": "enable",
                          "logging": "disable",
                          "logging_priority": 0
                        },
                        "comment": "",
                        "gms_marked": False,
                        "set": {
                          "action": "inspect"
                        }
                      },
                      "65535": {
                        "match": {
                          "acl": ""
                        },
                        "misc": {
                          "rule": "enable",
                          "logging": "disable",
                          "logging_priority": 0
                        },
                        "comment": "",
                        "gms_marked": False,
                        "set": {
                          "action": "deny"
                        }
                      }
                    }
                  }
               }
            }
        }

        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sp1)

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Mode',
             'value': "Strict"
             }
            ]
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        self.flow_index = -1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2, port=self.ports[1], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        tgs = createSpecificTgInfos(self.traffic_src1, 'full')
        self.step.genStep("Stop traffic")
        tgs[0]['tgsess'].execute("killall curl")
        self.spsessions[0].execute('active-flows reset-all')
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))
        self.step.genStep("Stop traffic")
        tgs[0]['tgsess'].execute("killall iperf")
        self.spsessions[0].execute('active-flows reset-all')

        self.step.genStep("Disable inspection of flows in ZBF in default zone in appliance")
        sec_data = {
              "data": {
                "map1": {
                  "0_0": {
                    "prio": {
                      "10": {
                        "match": {
                          "acl": ""
                        },
                        "misc": {
                          "rule": "enable",
                          "logging": "disable",
                          "logging_priority": 0
                        },
                        "comment": "",
                        "gms_marked": False,
                        "set": {
                          "action": "allow"
                        }
                      },
                      "65535": {
                        "match": {
                          "acl": ""
                        },
                        "misc": {
                          "rule": "enable",
                          "logging": "disable",
                          "logging_priority": 0
                        },
                        "comment": "",
                        "gms_marked": False,
                        "set": {
                          "action": "deny"
                        }
                      }
                    }
                  }
               }
            }
        }

        self.configureSecurityPolicies(secmaps=sec_data, sps=self.sp1)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': "Allow"
             }
            ]
        self.sendallTraffic(src=self.traffic_src1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='internet', https=True, http_int='eth1', url=self.url1)
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip2, dst_domain=self.flow_dst_ip2, port=self.ports[1], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        self.validate_http_traffic()
        tgs = createSpecificTgInfos(self.traffic_src1, 'full')
        self.step.genStep("Stop traffic")
        tgs[0]['tgsess'].execute("killall curl")
        self.spsessions[0].execute('active-flows reset-all')
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1, ping=False, src_type='tg', dst_type='tg', dst_ip=self.flow_dst_ip1, tcp_ports=[self.ports[0]])
        time.sleep(10)  # Delay for flow entry to be available in the fetched flows list
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port=self.ports[0], sp=self.sp1, multiple_details=True, expected_flow_details=expected_flow_details))
        self.step.genStep("Stop traffic")
        tgs[0]['tgsess'].execute("killall iperf")
        self.spsessions[0].execute('active-flows reset-all')
