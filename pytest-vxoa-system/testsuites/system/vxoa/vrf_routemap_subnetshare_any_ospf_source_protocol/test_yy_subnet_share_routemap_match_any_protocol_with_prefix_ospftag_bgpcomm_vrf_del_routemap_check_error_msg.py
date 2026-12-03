import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_routemap_any_ospf,
    pytest.mark.skip()
]
class TestSubnetShareRouteMapMatchAnyPorotcolWithPrefixOspftagBgpCommVRFDelRoutemap(VxoaSubnetShareRouteMapAnyOspfVrfTemp, TestCase):
    """
    VXOA-62135: Testcase to improve code coverage.
    Testplan/Testcase numbers: Code_Coverage.xlsx/word_testplan/1
    Add inbound and outbound route maps.
    Configure bgp with added routemaps.
    Delete route maps
    Verify error messages in var/log/messages.
    author: Daneswari
    """

    def init(self):
        self.appliance_a = 'a'
        self.appliance_b = 'b'
        self.routemap_name_in = 'rtmap_red_inbound'
        self.routemap_name_out = 'rtmap_red_outbound'
        self.bgp_communities = '100:200'
        self.vrs_names = self.drive_data['vrnames']
        self.vr_g1_ips = [self.tb_params[x + '-G1'] for x in self.vrs_names]
        self.nbr_asn_red = 100
        self.bgp_in_maps_orig = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.appliance_b)
        self.bgp_out_maps_orig = applianceGetByIndex(RestURL.ROUTE_REDIST_MAP_BGP_OUT, self.appliance_b)

    def test_yy_subnet_share_routemap_match_any_protocol_with_prefix_ospftag_bgpcomm_vrf_del_routemap_check_error_msg(self):

        self.init()

        bgp_in_maps = copy.deepcopy(self.bgp_in_maps_orig)
        bgp_out_maps = copy.deepcopy(self.bgp_out_maps_orig)

        bgp_in_maps[self.routemap_name_in] = {"map_type": 'bgp-inbound',
                                              "self":str(self.routemap_name_in),
                                              "prio": bgp_in_maps['default_rtmap_bgp_inbound_br']['prio']}

        bgp_out_maps[self.routemap_name_out] = {"map_type": 'bgp-outbound',
                                              "self":str(self.routemap_name_out),
                                                "prio": bgp_out_maps['default_rtmap_bgp_outbound_br']["prio"]}
        self.step.genStep('Add inbound and outbound rtmaps.')
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, bgp_in_maps, self.appliance_b)
        appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_OUT,bgp_out_maps, self.appliance_b)
        self.step.genStep('Apply rtmaps to bgp peer')
        self.addBgpPeer(self.sps[1], segment=self.red_segment, peer_ip=self.vr_g1_ips[2], peer_asn=self.nbr_asn_red, rtmap_inbound=self.routemap_name_in, rtmap_outbound=self.routemap_name_out)
        appb_cli_sess = ApplianceSession(self.sps[1])
        self.step.genStep('Delete the added maps via cli')
        appb_cli_sess.execute('no rtmap '+ str(self.routemap_name_in))
        appb_cli_sess.execute('no rtmap '+ str(self.routemap_name_out))
        applianceCliToShell(appb_cli_sess)
        time.sleep(60)
        self.step.genStep('Verfy text in var/log/messgaes')
        log_res_inbound = appb_cli_sess.execute('grep -r "using inbound map" /var/log/messages')
        log_res_outbound = appb_cli_sess.execute('grep -r "using outbound map" /var/log/messages')
        assert_true(self.vr_g1_ips[2] in log_res_inbound)
        assert_true(self.vr_g1_ips[2] in log_res_outbound)
        applianceShellToCli(appb_cli_sess)

    def tearDown(self):

        try:
            self.step.genStep('Delete the added maps.')
            self.addBgpPeer(self.sps[1], segment=self.red_segment, peer_ip=self.vr_g1_ips[2], peer_asn=self.nbr_asn_red)
            self.step.genStep('updating bgp route map with default data')
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_IN, self.bgp_in_maps_orig, self.appliance_b)
            appliancePostByIndex(RestURL.ROUTE_REDIST_MAP_BGP_OUT, self.bgp_out_maps_orig, self.appliance_b)

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
