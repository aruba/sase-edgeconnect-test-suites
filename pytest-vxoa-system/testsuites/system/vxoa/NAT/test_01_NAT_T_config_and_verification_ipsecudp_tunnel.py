import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_nat_t_new_temp import *


pytestmark = [
    pytest.mark.system_test_vxoa_NAT_T,
    pytest.mark.test_01_NAT_T_config_and_verify
]
class Test01NATConfigAndVerify(SystemVxoaNewNatTTemp):
    """
    VXOA:NAT-T with ipsec udp tunnels
    Description:Two sided NAT-T configuration with cisco VR.
    Supported Version: <redacted-ip>+
    author: Jkumar
    Steps:
    1) create overlay and check for ipsec udp tunnel
    2) configure static NAT Flag
    3) Configure NAT rule on VR
    4) Verify tunnel built with new discovered ip address
    5) Send traffic
    6) Verify flow details

    """

    def setUp(self):
        self.base_init()
        self.init()

    def test_01_NAT_T_Config_Verification(self):
        self.step.genStep('Verify NAT-T on ECVA with Cisco VR')
        # create overlay
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        self.step.genInfo("verify tunnel remote IP without NAT")
        self.verifyTunnelUp(self.spsession[self.sps[1]['name']], self.tunnel_mpls, self.tb_params['vxa-wan0-ip'])
        self.verifyTunnelUp(self.spsession[self.sps[0]['name']], self.tunnel_mpls_b, self.tb_params['vxb-wan0-ip'])
        self.step.genInfo("change depo page of ECVA/B with static NAT IP")
        self.configNATIPUnderDeployment(self.natted_ip, self.natted_ip_b)
        time.sleep(30)
        self.step.genInfo("Execute cmds on VRs")
        self.execute_cmds_on_VR(self.vrs[0]['vr_sess'], self.cmds)
        self.execute_cmds_on_VR(self.vrs[1]['vr_sess'], self.cmds_b)
        time.sleep(60)
        self.step.genInfo("verify the NAT public ip on interface page")
        assert_true(self.verify_natted_ip_on_interface(self.sps[0], self.natted_ip))
        assert_true(self.verify_natted_ip_on_interface(self.sps[1], self.natted_ip_b))
        self.step.genInfo("Verify tunnel with nat IP's as remote IP")
        self.verifyTunnelUp(self.spsession[self.sps[1]['name']], self.tunnel_mpls, self.natted_ip)
        self.verifyTunnelUp(self.spsession[self.sps[0]['name']], self.tunnel_mpls_b, self.natted_ip_b)

        self.sendallTraffic(src=self.tg_name[0], dst=self.tg_name[1], src_ip=self.tb_params['tga-eth1'],
                            dst_ip=self.tb_params['tgb1-eth1'])
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'icmp'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': 'Catchall'
             }]
        self.verifyFlowDetail(src_ip=self.tb_params['tgb1-eth1'], dst_ip=self.tb_params['tga-eth1'], sp=self.sps[1],
                              port=['0'], expected_flow_details=expected_flow_details, multiple_details=True)

    def tearDown(self):
        try:
            self.removeBIO()
            self.abortTraffic(only_source=True)
        except Exception as e:
            logger.info(e)
        finally:
            self.restoreDeployment()
            self.execute_cmds_on_VR(self.vrs[0]['vr_sess'], self.undo_cmds)
            self.execute_cmds_on_VR(self.vrs[1]['vr_sess'], self.undo_cmds_b)
