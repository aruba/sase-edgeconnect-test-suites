import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.system_vxoa_bgp_local_asn,
    pytest.mark.Test_BGP_Local_ASN_TC_23
]
class Test_BGP_Local_ASN_TC_23(SystemVxoaBGPLocalASNTemp, TestCase):
    """
    VXOA-50344: BGP Local ASN - TC23: From Orchestrator disable "Include BGP Local ASN to routes sent to SD-WAN Fabric"
                and Verify this appliance removes its ASN to all its SP peers for all routes.
    author: jhuang
    """
    def init(self):
        self.vr_and_sp_setup = 0
        self.vr_and_sp_reset = 1
        # subnet shared matrix
        self.subnet_shared_matrix = {
            '0': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['disable', '123:4567']
            },
            '1': {
                'adv_subnet': 'enable',
                'adv_local_lan': 'enable',
                'adv_local_wan': 'enable',
                'adv_metric': 50,
                'adv_bgp': 'enable',
                'adv_ospf': ['enable', 0, 0],
                'adv_local_asn': 'enable',
                'adv_bgp_community': ['disable', '890:12345']
            }
        }

    def before(self):
        self.step.genStep('Get gms ip')
        self.gmsrest = GmsRest()
        self.gms_ip = GmsTestGlobals.getGMSHost()['mgmt_addr']
        self.step.genInfo('self.gms_ip: %s' % self.gms_ip)

        self.step.genStep('Config appliances gms ip')
        for sp, name in enumerate(self.sp_names):
            self.step.genStep('Set Orchestrator ip address for appliance: %s' % name)
            gms_json = {
                str(self.gms_ip): {
                    "self": str(self.gms_ip),
                    "ssl_enabled": True,
                    "keepalive_count": 1,
                    "port": 443
                }
            }
            ret = appliancePostBySp(RestURL.GMS_REACHABILITY, gms_json, self.sps[sp])
            self.step.genInfo(ret)

    def modifySubnetSharedSettings(self):
        self.configSubnetSharedOnSP()

    def additionalTestingAndValidation(self):
        self.step.genStep("From Orchestrator disbale 'Include BGP Local ASN to routes sent to SD-WAN Fabric'")
        self.step.genStep("Get appliances by Orchestrator REST API")
        app_data = getGmsRestSession(GmsRestURL.APPLIANCE)
        ecva_id = '0.NE'
        ecvc_id = '2.NE'
        for app in app_data:
            if app['hostName'].strip() == self.sp_names[0]:
                ecva_id = app['id'].strip()
            elif app['hostName'].strip() == self.sp_names[1]:
                ecvc_id = app['id'].strip()
        self.step.genInfo("ecva_id: %s, ecvc_id: %s" % (ecva_id, ecvc_id))

        self.step.genStep("[1/3] To communicate with appliance GET APIs directly.")
        ret_a1 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % ecva_id)
        self.step.genInfo(ret_a1['auto_subnet'])
        ret_c1 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % ecvc_id)
        self.step.genInfo(ret_c1['auto_subnet'])

        self.step.genStep("[2/3] To communicate with appliance POST APIs directly.")
        auto_subnet_a = {
            "auto_subnet": {
                "add_local_lan": True,
                "add_local_wan": True,
                "self": True,
                "add_local_metric": 50,
                "add_local_asn": False,
                "add_local_communities": True,
                "local_communities": self.subnet_shared_matrix['0']['adv_bgp_community'][1]
            }
        }
        auto_subnet_c = {
            "auto_subnet": {
                "add_local_lan": True,
                "add_local_wan": True,
                "self": True,
                "add_local_metric": 50,
                "add_local_asn": False,
                "add_local_communities": True,
                "local_communities": self.subnet_shared_matrix['1']['adv_bgp_community'][1]
            }
        }
        ret_a2 = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % ecva_id, auto_subnet_a)
        self.step.genInfo(ret_a2)
        ret_c2 = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % ecvc_id, auto_subnet_c)
        self.step.genInfo(ret_c2)

        self.step.genStep("[3/3] To communicate with appliance GET APIs directly.")
        ret_a3 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % ecva_id)
        self.step.genInfo(ret_a3['auto_subnet'])
        ret_c3 = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_SYSTEM % ecvc_id)
        self.step.genInfo(ret_c3['auto_subnet'])

        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)

        self.step.genStep("Verify this appliance removes its ASN to all its SP peers for all routes.")
        exp_sess = self.spsessions[1]
        exp_asn = self.bgp_on_sp['0']['config'][1]
        exp_include = False

        local_route = (lab_credentials.get('ip_1251') + '/24')
        self.step.genStep("Local: %s" % local_route)
        ret11 = self.BGPCli.verifyIncludeBGPLocalASN(exp_sess, local_route, exp_asn, exp_include)
        assert_true(ret11)

        static_route = self.bgp_on_sp['0']['subnet'][0]
        self.step.genStep("Static: %s" % static_route)
        ret22 = self.BGPCli.verifyIncludeBGPLocalASN(exp_sess, static_route, exp_asn, exp_include)
        assert_true(ret22)

        bgp_route = self.bgp_on_vr['1']['subnet']
        self.step.genStep("BGP: %s" % bgp_route)
        ret33 = self.BGPCli.verifyIncludeBGPLocalASN(exp_sess, bgp_route, exp_asn, exp_include)
        assert_true(ret33)

        ospf_route = self.ospf_on_vr['3']['subnet']
        self.step.genStep("OSPF: %s" % ospf_route)
        ret44 = self.BGPCli.verifyIncludeBGPLocalASN(exp_sess, ospf_route, exp_asn, exp_include)
        assert_true(ret44)

    def test_BGP_Local_ASN_TC_23(self):
        self.systemVxoaBGPLocalASNTemp()
