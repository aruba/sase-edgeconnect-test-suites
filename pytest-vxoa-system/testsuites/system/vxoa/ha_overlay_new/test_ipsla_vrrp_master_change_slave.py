import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common_new,
    pytest.mark.ha_overlay_tunnel_common_vrf,
    pytest.mark.test_ipsla_vrrp_master_change_slave_new
]
class TestIPSLAVRRPMasterChangeSlave(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-48350: Automation Task for CFD VXOA-47926 IPSLA Tracking for VRRP Failed
    author: ytan
    """
    def init(self):
        pass

    def test_IPSLAVRRPMasterChangeSlave(self):
        output1 = self.getVRRPstatus(self.spsessions[0], "lan0")
        self.step.genInfo(output1)
        assert_true(output1[1].lower() == "master")
        self.step.genStep("Configure IPSLA and make it down to check VRRP state change")
        self.configHTTPIPSLA()
        time.sleep(120)
        output2 = self.getVRRPstatus(self.spsessions[0], "lan0")
        self.step.genInfo(output2)
        assert_true(output2[1].lower() == "backup")
        assert_true(int(output1[0]) - int(output2[0]) == 50)

        self.step.genStep("Down interface lan0 and Up again to check state")
        self.spsessions[0].execute("interface lan0 shutdown")
        time.sleep(2)
        self.spsessions[0].execute("no interface lan0 shutdown")
        time.sleep(10)
        output2 = None
        for i in range(10):
            output2 = self.getVRRPstatus(self.spsessions[0], "lan0")
            self.step.genInfo(output2)
            if output2[1].lower() == "backup":
                break
            else:
                time.sleep(5)

        assert_true(output2[1].lower() == "backup")
        assert_true(int(output1[0]) - int(output2[0]) == 50)

    def configHTTPIPSLA(self):
        self.step.genStep('Add IP SLA rule for HTTP Ping monitor on appliance.')
        json_data = {
                "MGR_ip-monitor_2": {
                    "mgrName": "MGR_ip-monitor_2",
                    "operation": {
                        "OPR_ip-monitor_3": {
                            "type": "ip-monitor",
                            "ip-monitor-ip": (lab_credentials.get('ip_2655')),
                            "ka": 1,
                            "up-thresh": 3,
                            "dn-thresh": 30,
                            "port-name": "wan1"
                        }
                    },
                    "upAction": {
                        "UP_ACTION_vrrp-prio_5": {
                            "type": "vrrp-prio",
                            "port-name": "lan0",
                            "inc": "50"
                        }
                    },
                    "downAction": {
                        "DN_ACTION_vrrp-prio_4": {
                            "type": "vrrp-prio",
                            "port-name": "lan0",
                            "dec": "50"
                        }
                    },
                    "enable": True,
                    "enabeStr": "Yes",
                    "comment": "",
                    "interval": 30,
                    "gms_marked": False
                }
        }
        ret = appliancePostBySp(RestURL.IPSLA_CONFIG_MANAGERS, json_data, self.sps[0])
        self.step.genStep("Create IPSLA Response: %s" % ret)


    def getVRRPstatus(self,sess, interface):
        self.step.genStep('Get the current status of VRRP:')
        response = sess.execute('show vrrp brief')
        lines = response.split("\r\n")
        lines_count = len(lines)
        default_prio = None
        state = None
        for j in range(lines_count):
            row = lines[j].strip().split()
            if len(row) > 0 and row[0] != "show" and row[0] != "Intf" and row[0] != "%" and row[0] == interface:
                if row[0]:
                    self.step.genStep('In group %s, Interface %s - Priority is %s, State is %s' % (row[1], row[0], row[8], row[6]))
                    if row[0] == interface:
                        default_prio = row[8]
                        state = row[6]
                        break

        return [default_prio, state]

    def tearDown(self):
        self.step.genStep('Delete IP SLA on appliance')
        self.spsessions[0].execute('no ip-tracking action DN_ACTION_vrrp-prio_4')
        self.spsessions[0].execute('no ip-tracking action UP_ACTION_vrrp-prio_5')
        self.spsessions[0].execute('no ip-tracking manager MGR_ip-monitor_2')
        self.spsessions[0].execute('no ip-tracking operation OPR_ip-monitor_3')
        self.restoreVRRPPriority()
        time.sleep(30)

