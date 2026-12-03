import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp

pytestmark = [
    pytest.mark.cfd_TE791,
    pytest.mark.test_cfd_TE791_tc08
]
class TestCFDTE791TC08(SystemVxoaTemp, TestCase):
    """
    Jira ID: VXOA-60405
    CFD VXOA-60071/TE-791
    Verify IPF with flow reset and matching packets of same flow ingress and egress via same wan interface irrespective of route metric.
    features: port forwarding, IPF, reset flows
    author: Daneswari
    """
    def setUp(self):
        self.base_init()
        self.port = 0 #icmp traffic
        self.wanemsession = createWanemCliSession()
        self.wan_interface = self.drive_data['wan_ifaces'][0]  #wan0
        self.test_app = self.drive_data['req_app'][0]  #appc
        self.tgs = createSpecificTgInfos(self.drive_data['req_tg'], 'full')

    def test_cfd_TE791_tc08(self):
        self.step.genStep("Configure the Inbound Port Forwarding Rule")
        ##security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.spsession[self.test_app].execute("interface %s security-mode %d" % (self.wan_interface, 2))
        self.spsession[self.test_app].execute('system dnat-rules add "%s/32,%s/32,0-65535,any,%s,0-65535,false,,%s,0"' % (self.tb_params['WANEM_DPIP3'],self.tb_params['SP3_APPIP'],self.tb_params['TG2_DPIP'], self.wan_interface))
        self.spsession[self.test_app].execute('show system dnat-rules')
        time.sleep(2)
        self.step.genStep("Run traffic")
        self.wanemsession.execute('nohup ping -c 500 %s &' % (self.tb_params['SP3_APPIP']))
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Passthrough_MPLS1_'+self.wan_interface
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'Passthrough_MPLS1_'+self.wan_interface
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Ingress interface',
             'value': self.wan_interface
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': 'lan0'
             }
        ]
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['WANEM_DPIP3'], dst_ip=self.tb_params['TG2_DPIP'], sp=self.sps[2], port=str(self.port), multiple_details=True, expected_flow_details=expected_flow_details))
        self.spsession[self.test_app].execute("active-flows reset-all")
        time.sleep(20)
        self.step.genStep("Verify traffic")
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['WANEM_DPIP3'], dst_ip=self.tb_params['TG2_DPIP'],
                                          sp=self.sps[2], port=str(self.port), multiple_details=True,
                                          expected_flow_details=expected_flow_details))

    def tearDown(self):
        # delete dnat rule added by preconfig
        self.step.genStep("clear dnat rules")
        self.spsession[self.test_app].execute("interface %s security-mode %d" % (self.wan_interface, 0))
        self.spsession[self.test_app].execute('system dnat-rules delete')
        self.wanemsession.execute('killall -9 ping')