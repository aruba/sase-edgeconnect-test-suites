import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multivrf_traceroute,
    pytest.mark.traceroute_vrf
]
class test_multivrf_traceroute(SystemVxoaBGPvrf, TestCase):
    '''
    Steps followed in this script
        #fwmode tested: AllowAll, Stateful, StatefulSNAT, Harden
        #lan0 of both appliance in Red segment and lan1 in Default segment
        #Configure wan0,wan1 fwmode
        #traceroute tgb data path ip from tga 
        #traceroute tgb2 data path ip from tga2 
        #traceroute wanem eth0 ip from tga2
        #Verify traceroute output 
        #Verify flow details in SP0

    author: vnatarajan
    '''
    def init(self):
        self.ports=None
        self.sp1_lan0_ip=self.tb_params[self.drive_data['sp1_lan'][0]]
        self.sp2_lan0_ip=self.tb_params[self.drive_data['sp2_lan'][0]]
        self.sp1_lan1_ip=self.tb_params[self.drive_data['sp1_lan'][1]]
        self.sp2_lan1_ip=self.tb_params[self.drive_data['sp2_lan'][1]]
        self.wanem_sp1_wan0_ip=self.tb_params[self.drive_data['wanem'][0]]
        self.default_id=self.get_segment_id()
        self.red_id=self.get_segment_id('Red')

    def test_multivrf_traceroute(self):
        self.trace_route_path_passthrough=[self.sp1_lan1_ip, self.wanem_sp1_wan0_ip]
        self.trace_route_path_red=[self.sp1_lan0_ip,self.sp2_lan0_ip,self.tgs[1]['datapath_ip']]
        self.trace_route_path=[self.sp1_lan1_ip,self.sp2_lan1_ip,self.tgs[3]['datapath_ip']]
        self.expected_flow_details_red = [{'section' : 'General', 'sub_section' : 'Route', 'flow_field' : 'Overlay', 'value' : 'Catchall'},{'section' : 'General','sub_section' : 'Route','flow_field' : 'Application','value' : 'Traceroute (port-protocol)'},{'section' : 'General','sub_section' : 'Segments','flow_field' : 'Source Segment','value' : 'Red ({})'.format(self.red_id)}]
        self.expected_flow_details_default = [{'section' : 'General', 'sub_section' : 'Route', 'flow_field' : 'Overlay', 'value' : 'Catchall'},{'section' : 'General','sub_section' : 'Route','flow_field' : 'Application','value' : 'Traceroute (port-protocol)'},{'section' : 'General','sub_section' : 'Segments','flow_field' : 'Source Segment','value' : 'Default ({})'.format(self.default_id)}]
        self.expected_flow_details_pass_through = [{'section' : 'General', 'sub_section' : 'Route', 'flow_field' : 'Configured Tx Action', 'value' : 'pass-through'},{'section' : 'General','sub_section' : 'Route','flow_field' : 'Application','value' : 'Traceroute (port-protocol)'},{'section' : 'General','sub_section' : 'Segments','flow_field' : 'Source Segment','value' : 'Default ({})'.format(self.default_id)}]

        for fwmode in [['AllowAll','AllowAll'],['Stateful','Stateful'],['StatefulSNAT','StatefulSNAT'],['Harden','Harden']]:
            self.step.genInfo('Update Fw mode of all wan interfaces. Mode:{}'.format(fwmode))
            self.update_deployment_profile_vrf(self.sps[0],interfaces=self.drive_data['interfaces'],fwmodes=fwmode) 
            time.sleep(60)
            self.step.genInfo('Trace route test on VRF Red')
            self.resetFlows()
            o=self.traceroute_from_tg(self.tgs[0],self.tgs[1]['datapath_ip'])
            self.step.genStep("Verify flow details in appliance")
            #assert_true(self.verifyFlowsCount(1,sp=self.sps[0],src_ip=self.tgs[0]['datapath_ip'],dst_ip=self.tgs[1]['datapath_ip'],protocol='udp',loops=5,interval=6))
            assert_true(self.verifyFlowDetail(sp=self.sps[0],src_ip=self.tgs[0]['datapath_ip'],dst_ip=self.tgs[1]['datapath_ip'],multiple_details=True,expected_flow_details=self.expected_flow_details_red,loops=6,interval=5))
            assert_equal(self.trace_route_path_red,o,'Traceroute path is not as expected. Expected {}\nActual {}'.format(self.trace_route_path_red,o))

            self.step.genInfo('Trace route test on VRF Default')
            self.resetFlows()
            time.sleep(10)
            o=self.traceroute_from_tg(self.tgs[2],self.tgs[3]['datapath_ip'])
            self.step.genStep("Verify flow details in appliance")
            #assert_true(self.verifyFlowsCount(1,sp=self.sps[0],src_ip=self.tgs[2]['datapath_ip'],dst_ip=self.tgs[3]['datapath_ip'],protocol='udp',loops=5,interval=6))
            assert_true(self.verifyFlowDetail(sp=self.sps[0],src_ip=self.tgs[2]['datapath_ip'],dst_ip=self.tgs[3]['datapath_ip'],multiple_details=True,expected_flow_details=self.expected_flow_details_default,loops=6,interval=5))
            # if fwmode == ['Stateful', 'Stateful'] or ['StatefulSNAT','StatefulSNAT']:
            #     self.trace_route_path=[self.sp1_lan1_ip,self.sp2_lan1_ip,'*',self.tgs[3]['datapath_ip']]

            assert_equal(self.trace_route_path,o,'Traceroute path is not as expected. Expected {}\nActual {}'.format(self.trace_route_path,o))

            self.step.genInfo('Trace route test on VRF Default:Passthrough')
            self.resetFlows()
            o=self.traceroute_from_tg(self.tgs[2],self.wanem_sp1_wan0_ip)
            self.step.genStep("Verify flow details in appliance")
            #assert_true(self.verifyFlowsCount(1,sp=self.sps[0],src_ip=self.tgs[2]['datapath_ip'],dst_ip=self.wanem_sp1_wan0_ip,protocol='udp',loops=5,interval=6))
            assert_true(self.verifyFlowDetail(sp=self.sps[0],src_ip=self.tgs[2]['datapath_ip'],dst_ip=self.wanem_sp1_wan0_ip,multiple_details=True,expected_flow_details=self.expected_flow_details_pass_through,loops=6,interval=5))
            if fwmode != ['Harden','Harden']:
                assert_equal(self.trace_route_path_passthrough,o,'Traceroute path is not as expected. Expected {}\nActual {}'.format(self.trace_route_path,o))
            if fwmode == ['Harden','Harden']:
                self.step.genInfo('In Harden mode, traceroute to wanem may not complete successfully due to strict security policies.')

    def after(self):
        pass
