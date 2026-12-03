import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp,
    pytest.mark.Test_VRRP_TC_03
]
class Test_VRRP_TC_03(SystemVxoaVRRPTemp, TestCase):
    """
    VXOA-50873: vrrp_03: Verify that multiple VRRP instances can be configured on the same LAN subnet;
    author: jhuang
    """
    def init(self):
        # Rest Type: user vxoa or gms rest api;
        self.vrrp_rest_type = 'vxoa'

        # VRRP Config
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1427')),
                    "adv_timer": 1,
                    "priority": 130,
                    "preempt": True,
                    "auth": "abcdefg",
                    "desc": "Default.b.g.10"
                },
                '20': {
                    "group_id": 20,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1453')),
                    "adv_timer": 2,
                    "priority": 132,
                    "preempt": True,
                    "auth": "hijklmn",
                    "desc": "Default.b.g.20"
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1427')),
                    "adv_timer": 1,
                    "priority": 128,
                    "preempt": True,
                    "auth": "opqrst",
                    "desc": "Default.c.g.10"
                },
                '20': {
                    "group_id": 20,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1453')),
                    "adv_timer": 2,
                    "priority": 127,
                    "preempt": True,
                    "auth": "uvwxyz",
                    "desc": "Default.c.g.20"
                }
            }
        }

        # VRRP Modify
        self.vrrp_mfg = {
            # SP
            '0': {
                # Group ID
                '30': {
                    "group_id": 30,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1420')),
                    "adv_timer": 5,
                    "priority": 230,
                    "preempt": True,
                    "auth": "abcd1234",
                    "desc": "Modify.b.g.30"
                },
                '40': {
                    "group_id": 40,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1451')),
                    "adv_timer": 5,
                    "priority": 232,
                    "preempt": False,
                    "auth": "abcd2345",
                    "desc": "Modify.b.g.40"
                }
            },
            '1': {
                '30': {
                    "group_id": 30,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1420')),
                    "adv_timer": 10,
                    "priority": 228,
                    "preempt": True,
                    "auth": "efgh5678",
                    "desc": "Modify.c.g.30"
                },
                '40': {
                    "group_id": 40,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": (lab_credentials.get('ip_1451')),
                    "adv_timer": 10,
                    "priority": 227,
                    "preempt": False,
                    "auth": "efgh0123",
                    "desc": "Modify.c.g.40"
                }
            }
        }

    def before(self):
        self.modifyLanSideMask(16)

    def verifyTestScenarios(self):
        self.configVRRPByRest(self.vrrp_cfg)
        self.verifyVRRPParams(self.vrrp_cfg)

        self.configVRRPByRest(self.vrrp_mfg)
        self.verifyVRRPParams(self.vrrp_mfg)

        self.step.genStep('Verify VRRP configurations are retained after save and reboot.')
        self.rebootAppliance(0)
        self.rebootAppliance(1)
        self.verifyVRRPParams(self.vrrp_mfg)

        self.configVRRP(self.vrrp_cfg)
        self.verifyVRRPParams(self.vrrp_cfg)

        self.configVRRP(self.vrrp_mfg)
        self.verifyVRRPParams(self.vrrp_mfg)

    def after(self):
        self.modifyLanSideMask(24)

    def test_VRRP_TC_03(self):
        self.systemVxoaVRRPTemp()
