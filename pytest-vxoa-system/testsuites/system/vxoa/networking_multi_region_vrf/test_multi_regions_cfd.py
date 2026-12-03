import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multi_regions_cfd,
    pytest.mark.Multi_Region_CFD
]
class test_multi_regions_cfd(SystemVxoaBGPCFD, TestCase):
    '''
    author: vnatarajan
    '''
    def init(self):
        self.sp_ix=self.drive_data['sp_list']
        self.regionA_hub1=int(self.sp_ix[0])
        self.regionA_hub2=int(self.sp_ix[1])
        self.regionA_spoke=int(self.sp_ix[2])
        self.regionC_hub=int(self.sp_ix[3])
        self.regionC_spoke1=int(self.sp_ix[4])
        self.regionC_spoke2=int(self.sp_ix[5])
        a=self.drive_data['dst_nw']
        self.dst_nw='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.tg_name=self.drive_data['tg_vxoa_57825']

    def test_multi_regions_cfd(self):
        self.tgs[0]['tgsess'].execute('killall ping')
        self.delete_static_routes(self.sps[self.regionA_hub1])
        self.delete_static_routes(self.sps[self.regionA_hub2])
        #self.resetFlows(self.spsessions[self.regionA_hub1])
        #self.resetFlows(self.spsessions[self.regionA_hub2])
        RegionA_hub1_name=re.search('hostname ([^\r\n]+)', self.sps[self.regionA_hub1]['init_script']).group(1)
        RegionA_hub2_name=re.search('hostname ([^\r\n]+)', self.sps[self.regionA_hub2]['init_script']).group(1)
        self.step.genStep("Configure peer priority")
        self.set_peer_priority(self.sps[self.regionA_spoke],{RegionA_hub1_name: 100, RegionA_hub2_name : 200})
        self.step.genStep("Configure static route on hub:{} to reduce metric of subshared route".format(RegionA_hub2_name))
        self.create_static_route(self.sps[self.regionA_hub2],subnet=self.dst_nw,metric=50)
        self.step.genStep("Verify metric of routes learned from both Hub")
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.dst_nw,**{'peername': RegionA_hub1_name,'metric': '150','state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.dst_nw,**{'peername': RegionA_hub2_name,'metric': '50','state': 'UP'}))
        self.step.genStep("Send traffic from tg and ensure hub:{} is choosen".format(RegionA_hub2_name))
        self.sendallTraffic(src=self.tg_name[0], dst=self.tg_name[1])
        self.step.genStep("Verify flow is redirected via HUB:{}".format(RegionA_hub2_name))
        assert_true(self.verifyFlowDetail(sp=self.sps[self.regionA_hub2],sub_section='Route',src_ip=self.tgs[0]['datapath_ip'],dst_ip=self.tgs[1]['datapath_ip'],port='0',flow_field='Protocol',value='icmp',loops=5,interval=6))
        self.step.genStep("Verify flow is not redirected via HUB:{}".format(RegionA_hub1_name))
        assert_false(self.verifyFlowDetail(sp=self.sps[self.regionA_hub1],sub_section='Route',src_ip=self.tgs[0]['datapath_ip'],dst_ip=self.tgs[1]['datapath_ip'],port='0',flow_field='Protocol',value='icmp',loops=2,interval=2))


        self.step.genStep("Delete configured static route to make metric of both hub adverdised route same")
        self.delete_static_routes(self.sps[self.regionA_hub2])
        self.step.genStep("Verify metric of routes learned from both Hub are equal")
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.dst_nw,**{'peername': RegionA_hub2_name,'metric': '150','state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.dst_nw,**{'peername': RegionA_hub1_name,'metric': '150','state': 'UP'}))
        time.sleep(20)
        self.step.genStep("Ensure appliance redirect existing flow based on peer priority when metric is same")
        self.step.genStep("Verify flow is redirected via HUB:{}".format(RegionA_hub1_name))
        assert_true(self.verifyFlowDetail(sp=self.sps[self.regionA_hub1],sub_section='Route',src_ip=self.tgs[0]['datapath_ip'],dst_ip=self.tgs[1]['datapath_ip'],port='0',flow_field='Protocol',value='icmp',loops=5,interval=6))
        self.step.genStep("Verify flow is not redirected via HUB:{}".format(RegionA_hub2_name))
        assert_false(self.verifyFlowDetail(sp=self.sps[self.regionA_hub2],sub_section='Route',src_ip=self.tgs[0]['datapath_ip'],dst_ip=self.tgs[1]['datapath_ip'],port='0',flow_field='Protocol',value='icmp',loops=2,interval=2))


        self.step.genStep("Configure static route on hub:{} to reduce metric of subshared route".format(RegionA_hub2_name))
        self.create_static_route(self.sps[self.regionA_hub2],subnet=self.dst_nw,metric=50)
        self.step.genStep("Verify metric of routes learned from both Hub")
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.dst_nw,**{'peername': RegionA_hub1_name,'metric': '150','state': 'UP'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.dst_nw,**{'peername': RegionA_hub2_name,'metric': '50','state': 'UP'}))
        self.step.genStep("Verify flow is redirected via HUB:{}".format(RegionA_hub2_name))
        assert_true(self.verifyFlowDetail(sp=self.sps[self.regionA_hub2],sub_section='Route',src_ip=self.tgs[0]['datapath_ip'],dst_ip=self.tgs[1]['datapath_ip'],port='0',flow_field='Protocol',value='icmp',loops=5,interval=6))
        self.step.genStep("Verify flow is not redirected via HUB:{}".format(RegionA_hub1_name))
        assert_false(self.verifyFlowDetail(sp=self.sps[self.regionA_hub1],sub_section='Route',src_ip=self.tgs[0]['datapath_ip'],dst_ip=self.tgs[1]['datapath_ip'],port='0',flow_field='Protocol',value='icmp',loops=2,interval=2))
        self.abortTraffic()

    def after(self):
        self.step.genStep("Clear configuration")
        self.tgs[0]['tgsess'].execute('killall ping')
        self.delete_static_routes(self.sps[self.regionA_hub2])
        self.set_peer_priority(self.sps[self.regionA_spoke])

