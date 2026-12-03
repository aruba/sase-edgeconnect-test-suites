import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp

pytestmark = [
    pytest.mark.cfd_TE791,
    pytest.mark.test_cfd_TE791_tc06
]
class TestCFDTE791TC06(SystemVxoaTemp, TestCase):
    """
    Jira ID: VXOA-60404
    CFD VXOA-60071/TE-791
    Verify IPF with adding a default route with better metric than wan0 and matching packets of same flow ingress and egress via same non-wan0 interface irrespective of route metric.
    features: port forwarding, IPF, routing
    author: Daneswari
    """
    def setUp(self):
        self.base_init()
        self.port = 9006
        self.wanemsession = createWanemCliSession()
        self.wan_interface = self.drive_data['wan_ifaces'][1]  #wan2
        self.test_app = self.drive_data['req_app'][0]  #appc
        self.tgs = createSpecificTgInfos(self.drive_data['req_tg'], 'full')

    def test_cfd_TE791_tc06(self):
        ##security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.spsession[self.test_app].execute("interface %s security-mode %d" % (self.wan_interface, 2))
        #adding a default route with better metric than wan0
        self.step.genStep("Add default route for "+ self.wan_interface + " with lower metric than wan0")
        self.org_app_routes = applianceGetByIndex(RestURL.NETWORK_ROUTES, self.test_app)
        new_routes_b = copy.deepcopy(self.org_app_routes)
        new_routes_b['mgmt'].append({'nexthopId': '2', 'nexthop': self.tb_params['WANEM_DPIP4'], 'dynamic': False,
                                     'source': '0.0.0.0', 'prefix': '0.0.0.0/0', 'active': True,
                                    'ifname': self.wan_interface, 'metric': 100})
        appliancePostByIndex(RestURL.NETWORK_ROUTES, new_routes_b, self.test_app)
        self.step.genStep("Configure the Inbound Port Forwarding Rule")
        self.spsession[self.test_app].execute('system dnat-rules add "%s/32,%s/32,0-65535,any,%s,0-65535,false,,%s,0"' % (self.tb_params['WANEM_DPIP4'],self.tb_params['SP3_WAN2_IP'],self.tb_params['TG2_DPIP'], self.wan_interface))
        self.spsession[self.test_app].execute('show system dnat-rules')
        self.step.genStep("Run traffic")
        self.tgs[0]['tgsess'].execute('nohup iperf -s -p %d &' % self.port)
        time.sleep(2)
        self.wanemsession.execute('nohup iperf -c %s -p %d -t 120 &' % (self.tb_params['SP3_WAN2_IP'], self.port))
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Passthrough_MPLS2_'+self.wan_interface
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Rx Action',
             'value': 'Passthrough_MPLS2_'+self.wan_interface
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
        self.step.genStep("Verify traffic")
        assert_true(self.verifyFlowDetail(src_ip=self.tb_params['WANEM_DPIP4'], dst_ip=self.tb_params['TG2_DPIP'], sp=self.sps[2], port=str(self.port), multiple_details=True, expected_flow_details=expected_flow_details))

    def tearDown(self):
        # delete dnat rule added by preconfig
        self.step.genStep("clear dnat rules")
        self.spsession[self.test_app].execute("interface %s security-mode %d" % (self.wan_interface, 0))
        self.spsession[self.test_app].execute('system dnat-rules delete')
        self.step.genStep("Restore original routes")
        appliancePostByIndex(RestURL.NETWORK_ROUTES, self.org_app_routes, self.test_app)
        self.tgs[0]['tgsess'].execute('killall -9 iperf')
        self.wanemsession.execute('killall -9 iperf')