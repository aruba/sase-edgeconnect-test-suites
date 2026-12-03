import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_int_passthrough_shape,
    pytest.mark.test_aa_int_passthrough_shape_setup
]
class TestIntPassthroughShapeSetup(TestCase, FlowsHelpers):
    """
    Setup for Interface Passthrough Tunnel shaping testcases.
    author: srath
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.gmsrest = GmsRest()
        self.ol_fallback_bestroute = self.drive_data['overlays'][0]
        self.ol_fallback_drop = self.drive_data['overlays'][1]
        self.ol_fallback_mpls = self.drive_data['overlays'][2]
        self.ol_fallback_inet = self.drive_data['overlays'][3]
        self.intlabels = self.drive_data['intlabels']
        self.sps = ApMgmGlobals.getallAppliance()
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tunnelspsessions = [self.spsessions[0], self.spsessions[2]]
        self.tunnelUpCount = 9

        self.HA_appliances = self.drive_data['HA_appliances']
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.nepks = [a_ne, b_ne, c_ne]

        self.vrrp_vip_address = self.drive_data['vrrp_vip_address'][0]
        self.vrrp_rest_type = 'gms'
        self.vrrp_priority = int(self.drive_data['vrrp_priority'][0])
        self.vrrp_cfg = {
            # SP
            '0': {
                # Group ID
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_vip_address,
                    "adv_timer": 1,
                    "priority": self.vrrp_priority,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecva_vrrp_by_default"
                }
            },
            '1': {
                '10': {
                    "group_id": 10,
                    "interface": "lan0",
                    "enable": "Up",
                    "vipaddr": self.vrrp_vip_address,
                    "adv_timer": 1,
                    "priority": self.vrrp_priority,
                    "preempt": True,
                    "auth": "",
                    "desc": "ecvb_vrrp_by_default"
                }
            }
        }

    def test_IntPassShapeSetup(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        self.__enableSubnetSharingAndAddLocal()

        self.step.genStep("Add Overlays.")
        self.__addOverlays()
        self.configVRRPByRest(sps=self.HA_appliances, exp_cfg=self.vrrp_cfg)
        time.sleep(120)

    def __enableSubnetSharingAndAddLocal(self):
        subents = {"auto_subnet":{"self":True,"add_local_lan":True,"add_local_wan":True}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subents, x), self.sps))

    def __addOverlays(self):
        ol_fallback_bestroute = {'name': self.ol_fallback_bestroute,
                       'wanPorts': {"primary": ['1'], "backup": []},
                       'boostTraffic': True,
                       'zoneId': 0,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"], "localBreakout": {"primary": ["2"], "backup": []}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_bestroutefb\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        ol_fallback_mpls = {'name': self.ol_fallback_mpls,
                   'wanPorts': {"primary": ['1', '2'], "backup": []},
                   'boostTraffic': True,
                   'zoneId': 0,
                   'overlayFallbackOption': 'label_1',
                   'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                      "localBreakout": {"primary": ["2"], "backup": []}},
                   'match': {
                       "overlayAcl": "{\"data\":{\"Overlay_mplsfb\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        ol_fallback_inet = {'name': self.ol_fallback_inet,
                   'wanPorts': {"primary": ['1', '2'], "backup": []},
                   'boostTraffic': True,
                   'zoneId': 0,
                   'overlayFallbackOption': 'label_2',
                   'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                      "localBreakout": {"primary": ["2"], "backup": []}},
                   'match': {
                       "overlayAcl": "{\"data\":{\"Overlay_inetfb\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.addOverlay(ol_fallback_bestroute)
        self.gmsrest.addOverlay(ol_fallback_mpls)
        self.gmsrest.addOverlay(ol_fallback_inet)

    def configVRRPByRest(self, sps=[], exp_cfg={}):
        for sp, name in enumerate(sps):
            vrrp_data = []
            if exp_cfg != {}:
                for key in exp_cfg[str(sp)]:
                    exp_vrrp = exp_cfg[str(sp)][str(key)]
                    vrrp_tmp = {
                        "pkt_trace": False,
                        "adv_timer": exp_vrrp['adv_timer'],
                        "preempt": exp_vrrp['preempt'],
                        "holddown": 10,
                        "auth": exp_vrrp['auth'],
                        "desc": exp_vrrp['desc'],
                        "enable": exp_vrrp['enable'],
                        "priority": exp_vrrp['priority'],
                        "vipaddr": exp_vrrp['vipaddr'],
                        "interface": exp_vrrp['interface'],
                        "groupId": exp_vrrp['group_id']
                    }
                    vrrp_data.append(vrrp_tmp)
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            if self.vrrp_rest_type == 'gms':
                add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.nepks[sp], vrrp_data)
            else:
                add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)

    def tearDown(self):
        list(map(lambda x: x.close(), self.spsessions))
