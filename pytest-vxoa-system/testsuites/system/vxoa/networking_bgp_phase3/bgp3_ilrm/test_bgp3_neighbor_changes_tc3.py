import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_phase3,
    pytest.mark.bgp3_ilrm,
    pytest.mark.Test_BGP3_Neighbor_Changes_TC3
]
class Test_BGP3_Neighbor_Changes_TC2(SystemVxoaBGPPhaseThreeTemp, TestCase):
    """
    VXOA-47788: BGP3 Neighbor Changes Test Case 3 -
                Verify OSPF neighbor down alarm, and during neighbor up alarm should clear.
    author: jhuang
    """
    def init(self):
        self.sp_names = ['DC-ECV',]
        self.vr_names = ['VR3-DC', 'VR4-DC']
        self.vr_x_route = (lab_credentials.get('ip_2963'))
        self.sp_x_route = '%s/16' % self.vr_x_route
        self.bgp_on_sp = {
            '0': {
                'config': ['enable', 100, self.dc_wan0, 'enable', 'enable'],
                'neighbor': [
                    [self.vr3_g1, 103, 'enable', 0, 'branch', 511, self.peer_pwd, 'enable', 100, 0, 30, 90, 20]
                ],
                'subnet': [(lab_credentials.get('ip_0047') + '/32')]
            }
        }
        self.bgp_on_vr = {
            '0': {
                'asn': 103,
                'adv': ['static'],
                'local_pref': 100,
                'metric': 20,
                'neighbor': [
                    [self.dc_lan0, 100, self.peer_pwd, 60, 180, 0, 'HJR']
                ],
                'route-map': [
                    ['HJR', '', '', 100, 20]
                ],
                'subnet': self.vr_x_route
            }
        }
        self.ospf_on_sp = {
            '0': {
                'ospf': 'enable',
                'router_id': self.dc_lan1,
                'adv_ospf_to_sp': 'enable',
                'adv_bgp_to_ospf': ['disable', 1, 33, 8840],
                'adv_sp_to_ospf': ['disable', 2, 44, 8841],
                'adv_local_to_ospf': ['disable', 1, 55, 8842],
                'interfaces': [
                    ['lan1', (lab_credentials.get('ip_0004')), 1, 1, 'enable', 10, 20, 1, 4, ['None'], '']
                ]
            }
        }
        self.ospf_on_vr = {
            '1': {
                'process_id': 10,
                'router_id': self.vr4_g1,
                'redistribute': [
                    ['static', 66, 8231]
                ],
                'auth': [
                    [10, 'None', 'GigabitEthernet1']
                ],
                'network': [
                    [(lab_credentials.get('ip_0906')), ('255.255.255.0'), 10]
                ],
                'subnet': self.vr_x_route
            }
        }
        self.ospf_setup = 1
        # do not need tunnels for this case
        self.tunnels = []
        self.vr_and_sp_setup = 1
        self.vr_and_sp_reset = 1

    def verifyOSPFBehavior(self):
        self.step.genStep("Shutdown OSPF neighbor interface GigabitEthernet1")
        self.vrs[0]['vr_sess'].execute("", timeout=120)
        self.vrs[1]['vr_sess'].execute('conf t')
        self.vrs[1]['vr_sess'].execute('interface GigabitEthernet1')
        self.vrs[1]['vr_sess'].execute('shutdown')
        self.vrs[1]['vr_sess'].execute('end')
        time.sleep(20)
        ret = self.vrs[1]['vr_sess'].execute('show run | section interface GigabitEthernet1')
        self.step.genInfo("\r\n" + ret + "\r\n")
        assert_true('shutdown' in ret.strip())
        time.sleep(60)

        self.step.genStep("Verify OSPF neighbor down alarm")
        ret1 = self.spsessions[0].execute('show alarms outstanding')
        self.step.genInfo(ret1)
        down_alarm = False
        rows = ret1.split("\r\n")
        for i, alarm in enumerate(rows):
            alarm_s = alarm.strip()
            alarm_1 = ('gw:' + lab_credentials.get('ip_0908')) in alarm_s and 'Next-hop unreachable' in alarm_s
            alarm_2 = (lab_credentials.get('ip_0908')) in alarm_s and 'OSPF neighbor session is no longer in Full' in alarm_s
            if alarm_1 or alarm_2:
                down_alarm = True
                break
        assert_true(down_alarm)

        self.step.genStep("Bring Up OSPF Neighbor")
        self.vrs[1]['vr_sess'].execute("", timeout=120)
        self.vrs[1]['vr_sess'].execute('conf t')
        self.vrs[1]['vr_sess'].execute('interface GigabitEthernet1')
        self.vrs[1]['vr_sess'].execute('no shutdown')
        self.vrs[1]['vr_sess'].execute('end')
        self.vrs[1]['vr_sess'].execute('write', timeout=120)
        time.sleep(20)
        ret = self.vrs[1]['vr_sess'].execute('show run | section interface GigabitEthernet1')
        self.step.genInfo("\r\n" + ret + "\r\n")
        assert_true('shutdown' not in ret.strip())
        time.sleep(60)

        self.step.genStep("Verify OSPF neighbor down alarm should clear during neighbor up")
        ret2 = self.spsessions[0].execute('show alarms outstanding')
        self.step.genInfo(ret2)
        down_alarm_clear = True
        rows = ret2.split("\r\n")
        for i, alarm in enumerate(rows):
            alarm_s = alarm.strip()
            alarm_1 = ('gw:' + lab_credentials.get('ip_0908')) in alarm_s and 'Next-hop unreachable' in alarm_s
            alarm_2 = (lab_credentials.get('ip_0908')) in alarm_s and 'OSPF neighbor session is no longer in Full' in alarm_s
            if alarm_1 or alarm_2:
                down_alarm_clear = False
                break
        assert_true(down_alarm_clear)

    def after(self):
        self.step.genStep("Bring Up OSPF Neighbor")
        self.vrs[1]['vr_sess'].execute("", timeout=120)
        self.vrs[1]['vr_sess'].execute('conf t')
        self.vrs[1]['vr_sess'].execute('interface GigabitEthernet1')
        self.vrs[1]['vr_sess'].execute('no shut')
        self.vrs[1]['vr_sess'].execute('end')
        self.vrs[1]['vr_sess'].execute('write', timeout=120)
        time.sleep(15)

    def test_BGP3_Neighbor_Changes_TC3(self):
        self.systemVxoaBGPPhaseThreeTemp()