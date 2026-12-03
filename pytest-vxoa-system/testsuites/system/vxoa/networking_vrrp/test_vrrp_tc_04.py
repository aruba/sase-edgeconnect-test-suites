import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.system_vxoa_vrrp,
    pytest.mark.networking_vrrp,
    pytest.mark.Test_VRRP_TC_04
]
class Test_VRRP_TC_04(SystemVxoaVRRPTemp, TestCase):
    """
    VXOA-50882: vrrp_04: Verify that max of 100 VRRP instances can be successfully configured
                and the configurations are retained after reboot;
    author: jhuang
    """
    def init(self):
        # Rest Type: user vxoa or gms rest api;
        self.vrrp_rest_type = 'vxoa'

        # 100 Lan Side VLAN
        self.lan_vlan_subnet = (lab_credentials.get('ip_2641') + '/24')
        self.lan_vlan_count = 20
        self.lan_vlan_entry = {
            "ip": (lab_credentials.get('ip_2642')),
            "mask": "24",
            "vlan": "1",
            "subif": "",
            "wanNexthop": "",
            "wanSide": False,
            "lanSide": True,
            "dhcp": False,
            "harden": 0,
            "behindNAT": "none",
            "label": "",
            "maxBW": {},
            "zone": 0,
            "comment": ""
        }

        # VRRP Config
        self.vrrp_cfg = {}
        # VRRP Modify
        self.vrrp_mfg = {}
        # init
        for sp, name in enumerate(self.sp_names):
            self.vrrp_cfg[str(sp)] = {}
            self.vrrp_mfg[str(sp)] = {}
            for num in range(0, self.lan_vlan_count):
                vrrp_grp = num + 1
                vrrp_vip = str(self.lan_vlan_subnet).replace('.0/24', '.254')
                vrrp_tmp_c = {
                    "group_id": vrrp_grp,
                    "interface": "lan0.%s" % vrrp_grp,
                    "enable": "Up",
                    "vipaddr": "%s" % vrrp_vip,
                    "adv_timer": 1 if sp == 0 else 2,
                    "priority": 130 if sp == 0 else 100,
                    "preempt": True,
                    "auth": "abcdefg",
                    "desc": "%s.Default.%s" % (name, vrrp_grp)
                }
                self.vrrp_cfg[str(sp)][str(vrrp_grp)] = vrrp_tmp_c
                vrrp_tmp_m = {
                    "group_id": vrrp_grp,
                    "interface": "lan0.%s" % vrrp_grp,
                    "enable": "Up",
                    "vipaddr": "%s" % vrrp_vip,
                    "adv_timer": 3 if sp == 0 else 5,
                    "priority": 230 if sp == 0 else 200,
                    "preempt": True,
                    "auth": '12345678',
                    "desc": "%s.Modify.%s" % (name, vrrp_grp)
                }
                self.vrrp_mfg[str(sp)][str(vrrp_grp)] = vrrp_tmp_m
        self.step.genInfo("self.vrrp_cfg: %s" % self.vrrp_cfg)
        self.step.genInfo("self.vrrp_mfg: %s" % self.vrrp_mfg)

    def before(self):
        self.configLanSideVLANByRest()

    def verifyTestScenarios(self):
        self.configVRRPByRest(self.vrrp_cfg)
        self.verifyVRRPParams(self.vrrp_cfg)

        self.configVRRPByRest(self.vrrp_mfg)
        self.verifyVRRPParams(self.vrrp_mfg)

        self.step.genStep('Verify VRRP configurations are retained after save and reboot.')
        self.rebootAppliance(0)
        self.rebootAppliance(1)
        self.verifyVRRPParams(self.vrrp_mfg)

    def after(self):
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_nepk[0], self.deployment_init_b)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.sp_nepk[1], self.deployment_init_c)

    def test_VRRP_TC_04(self):
        self.systemVxoaVRRPTemp()
