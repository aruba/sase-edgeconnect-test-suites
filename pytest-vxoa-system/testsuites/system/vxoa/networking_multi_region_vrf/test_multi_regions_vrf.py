import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multi_regions_vrf,
    pytest.mark.Multi_Region_Vrf
]
class test_multi_regions_vrf(SystemVxoaMultiRegionvrf, TestCase):
    '''
    #Configure EBGP on Region A over segment Red
    #Configure EBGP on Region c over segment Default
    #Configure static subnet on Red segment: ecvc3, ecva2
    #Configure static subnet on Default segment: ecva3,ecvc1
    #Validate below test cases
           Verification of Hub and Spoke share route in the same Region
           Verification of Hub can share Spoke learned routes to other Spokes in the same region
           Verification of Hub share the routes learned from Spokes in its own region (say C) with Hubs in other regions (say A)
           Verification of hub share the routes learned from other region (say C) Hubs with its own region (Say A) Spokes
           Verification of hub has metric increased by configured value
           Verification of multiple Hubs in the same region sharing
           Verification of hub doesn't advertise routes learned from other region C Hubs with Hub in own region A
    #Clear configuration
           Verification of Hub and Spoke share route in the same Region
    author: vnatarajan
    '''
    def init(self):
        self.bgp_default=self.drive_data['Bgp_default']
        self.bgp_red=self.drive_data['Bgp_red']
        self.sp_ix_d=int(self.bgp_default[0])
        self.sp_ix_r=int(self.bgp_red[0])
        self.vr_ix_d=int(self.bgp_default[1])
        self.vr_ix_r=int(self.bgp_red[1])
        self.sp_ix=self.drive_data['sp_list']
        self.regionA_hub1=int(self.sp_ix[0])
        self.regionA_hub2=int(self.sp_ix[1])
        self.regionA_spoke=int(self.sp_ix[2])
        self.regionC_hub=int(self.sp_ix[3])
        self.regionC_spoke1=int(self.sp_ix[4])
        self.regionC_spoke2=int(self.sp_ix[5])
        self.bgp_config_default={'asn':'100','rtr_id':(lab_credentials.get('ip_0448'))}
        self.bgp_config_red={'asn':'300','rtr_id':(lab_credentials.get('ip_0385'))}
        self.bgp_config_default_neigh1={"remote_as": 200,'n_ip' : self.tb_params[self.bgp_default[3]]}
        self.bgp_config_red_neigh1={"remote_as": 400, 'n_ip' : self.tb_params[self.bgp_red[3]]}
        self.bgp_config_default_vr=['router bgp 200', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 100'.format(self.tb_params[self.bgp_default[2]]), 'exit', 'exit']
        self.bgp_config_red_vr=['router bgp 400', ' bgp log-neighbor-changes', 'redistribute connected', ' neighbor {} remote-as 300'.format(self.tb_params[self.bgp_red[2]]), 'exit', 'exit']
        self.static_nw=[(lab_credentials.get('ip_0134') + '/24'), (lab_credentials.get('ip_0148') + '/24'), (lab_credentials.get('ip_0167') + '/24'), (lab_credentials.get('ip_0220') + '/24')]
        a=self.drive_data['Bgp_default_learned_nw_appliance']
        b=self.drive_data['Bgp_red_learned_nw_appliance']
        c=self.drive_data['Bgp_default_learned_nw_vr']
        d=self.drive_data['Bgp_red_learned_nw_vr']
        e=self.drive_data['RegionA_spoke_default']
        f=self.drive_data['RegionA_hub1_default']
        g=self.drive_data['RegionA_hub2_default']
        h=self.drive_data['RegionC_spoke1_default']
        i=self.drive_data['RegionC_spoke2_default']
        j=self.drive_data['RegionC_hub_default']
        k=self.drive_data['RegionA_spoke_Red']
        l=self.drive_data['RegionA_hub2_Red']
        m=self.drive_data['RegionC_spoke2_Red']
        self.bgp_learned_route_default_sp='.'.join(self.tb_params[a[0]].split('.')[0:-1])+'.0/'+a[1]
        self.bgp_learned_route_red_sp='.'.join(self.tb_params[b[0]].split('.')[0:-1])+'.0/'+b[1]
        self.bgp_learned_route_default_vr='.'.join(self.tb_params[c[0]].split('.')[0:-1])+'.0/'+c[1]
        self.bgp_learned_route_red_vr='.'.join(self.tb_params[d[0]].split('.')[0:-1])+'.0/'+d[1]
        self.RegionA_spoke_default='.'.join(self.tb_params[e[0]].split('.')[0:-1])+'.0/'+e[1]
        self.RegionA_hub1_default='.'.join(self.tb_params[f[0]].split('.')[0:-1])+'.0/'+f[1]
        self.RegionA_hub2_default='.'.join(self.tb_params[g[0]].split('.')[0:-1])+'.0/'+g[1]
        self.RegionC_spoke1_default='.'.join(self.tb_params[h[0]].split('.')[0:-1])+'.0/'+h[1]
        self.RegionC_spoke2_default='.'.join(self.tb_params[i[0]].split('.')[0:-1])+'.0/'+i[1]
        self.RegionC_hub_default='.'.join(self.tb_params[j[0]].split('.')[0:-1])+'.0/'+j[1]
        self.RegionA_spoke_Red='.'.join(self.tb_params[k[0]].split('.')[0:-1])+'.0/'+k[1]
        self.RegionA_hub2_Red='.'.join(self.tb_params[l[0]].split('.')[0:-1])+'.0/'+l[1]
        self.RegionC_spoke2_Red='.'.join(self.tb_params[m[0]].split('.')[0:-1])+'.0/'+m[1]

    def test_multi_regions_vrf(self):
        RegionA_hub1_name=re.search('hostname ([^\r\n]+)', self.sps[self.regionA_hub1]['init_script']).group(1)
        RegionA_hub2_name=re.search('hostname ([^\r\n]+)', self.sps[self.regionA_hub2]['init_script']).group(1)
        self.step.genStep("Clear BGP configuration on VR")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
        self.step.genStep("Configure static routes on Appliance")
        self.create_static_route(self.sps[self.sp_ix_d],'Red',subnet=self.static_nw[0])
        self.create_static_route(self.sps[self.regionA_hub2],'Red',subnet=self.static_nw[1])
        self.create_static_route(self.sps[self.sp_ix_r],'Default',subnet=self.static_nw[2])
        self.create_static_route(self.sps[self.regionC_hub],'Default',subnet=self.static_nw[3])
        self.step.genStep("Configure BGP on Appliance")
        self.configbgp(self.sps[self.sp_ix_r],'Red',**self.bgp_config_red)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_r],vrfname='Red',**self.bgp_config_red_neigh1)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_red_vr,VR=self.vrs[self.vr_ix_r])
        self.show_vr_config(self.vrs[self.vr_ix_r])
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_red[3]],self.spsessions[self.sp_ix_r],'Red','Established',40))
        self.step.genStep("Configure BGP on Appliance")
        self.configbgp(self.sps[self.sp_ix_d],**self.bgp_config_default)
        self.ConfigBGPNeighbour(self.sps[self.sp_ix_d],vrfname='Default',**self.bgp_config_default_neigh1)
        self.step.genStep("Configure BGP on VR")
        self.ConfigVR(self.bgp_config_default_vr,VR=self.vrs[self.vr_ix_d])
        self.show_vr_config(self.vrs[self.vr_ix_d])
        self.step.genStep("Validate BGP status")
        assert_true(self.ValidateBGPStatus(self.tb_params[self.bgp_default[3]],appliance=self.spsessions[self.sp_ix_d],retry=40))
        self.step.genStep("Validate route learning and redistribution in appliance")

        self.step.genStep("Validate route redistribution over BGP by appliance:{}".format(self.sps[self.regionA_spoke]['name']))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_red_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.RegionA_hub2_Red))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.RegionC_spoke2_Red))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.static_nw[0]))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.static_nw[1]))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.bgp_learned_route_default_vr,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.RegionA_hub1_default,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.RegionC_hub_default,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.RegionC_spoke2_default,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.static_nw[2],1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_r],self.static_nw[3],1,1))
        self.step.genStep("Validate route learning in appliance : {}".format(self.sps[self.regionA_spoke]['name']))
        self.step.genStep("Validate routes in default VRF".format(self.sps[self.regionA_spoke]['name']))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.RegionA_hub1_default,**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.RegionA_hub2_default,**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.RegionC_spoke1_default,**{'state': 'UP', 'metric' : '150'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.RegionC_spoke2_default,**{'state': 'UP', 'metric' : '150'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.RegionC_hub_default,**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.static_nw[2],**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.static_nw[3],**{'state': 'UP','metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.bgp_learned_route_default_sp,**{'state': 'UP', 'metric' : '170'}))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.static_nw[0],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.static_nw[1],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.RegionA_spoke_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.RegionA_hub2_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.RegionC_spoke2_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.bgp_learned_route_red_sp,'Default',1,1))
        self.step.genStep("Validate routes in Red VRF".format(self.sps[self.regionA_spoke]['name']))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.RegionA_hub2_Red,'Red',**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.RegionA_spoke_Red,'Red',**{'state': 'UP', 'metric' : '50'}))

        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.RegionC_spoke2_Red,'Red',**{'state': 'UP', 'metric' : '150'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.static_nw[0],'Red',**{'state': 'UP', 'metric' : '150'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.static_nw[1],'Red',**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_spoke],self.bgp_learned_route_red_sp,'Red',**{'state': 'UP', 'metric' : '70'}))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.RegionA_spoke_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.RegionA_hub1_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.RegionA_hub2_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.RegionC_spoke1_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.RegionC_spoke2_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.RegionC_hub_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.static_nw[2],'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.static_nw[3],'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_spoke],self.bgp_learned_route_default_sp,'Red',1,1))



        self.step.genStep("Validate route learning in appliance : {}".format(self.sps[self.regionA_hub2]['name']))
        self.step.genStep("Validate routes in default VRF".format(self.sps[self.regionA_hub1]['name']))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.RegionA_spoke_default,**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.RegionA_hub1_default,**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.RegionC_spoke1_default,**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.RegionC_spoke2_default,**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.RegionC_hub_default,**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.static_nw[2],**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.static_nw[3],**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.bgp_learned_route_default_sp,**{'state': 'UP', 'metric' : '120'}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.static_nw[0],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.static_nw[1],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.RegionA_spoke_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.RegionC_spoke2_Red,'Default',1,1))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.bgp_learned_route_red_sp,'Red',**{'state': 'UP', 'metric' : '70'}))
        self.step.genStep("Verification of hub doesn't advertise routes learned from other region C Hubs with Hub in own region A")
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.RegionC_spoke1_default,'Default',1,1,**{'peername': RegionA_hub1_name}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.RegionC_spoke2_default,'Default',1,1,**{'peername': RegionA_hub1_name}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.RegionC_hub_default,'Default',1,1,**{'peername': RegionA_hub1_name}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.static_nw[3],'Default',1,1,**{'peername': RegionA_hub1_name}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.bgp_learned_route_default_sp,'Default',1,1,**{'peername': RegionA_hub1_name}))
        self.step.genStep("Validate routes in Red VRF".format(self.sps[self.regionA_hub1]['name']))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.RegionA_spoke_Red,'Red',**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.RegionC_spoke2_Red,'Red',**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.static_nw[0],'Red',**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub2],self.static_nw[1],'Red',**{'state': 'UP', 'metric' : '50'}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.RegionA_spoke_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.RegionA_hub1_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.RegionC_spoke1_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.RegionC_spoke2_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.RegionC_hub_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.static_nw[2],'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.static_nw[3],'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.bgp_learned_route_default_sp,'Red',1,1))
        self.step.genStep("Verification of hub doesn't advertise routes learned from other region C Hubs with Hub in own region A")
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.RegionC_spoke2_Red,'Red',1,1,**{'peername': RegionA_hub1_name}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub2],self.static_nw[0],'Red',1,1,**{'peername': RegionA_hub1_name}))



        self.step.genStep("Validate route learning in appliance : {}".format(self.sps[self.regionA_hub1]['name']))
        self.step.genStep("Validate routes in default VRF".format(self.sps[self.regionA_hub1]['name']))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.RegionA_spoke_default,**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.RegionA_hub2_default,**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.RegionC_spoke1_default,**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.RegionC_spoke2_default,**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.RegionC_hub_default,**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.static_nw[2],**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.static_nw[3],**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.bgp_learned_route_default_sp,**{'state': 'UP', 'metric' : '120'}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.static_nw[0],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.static_nw[1],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.RegionA_spoke_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.RegionA_hub2_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.RegionC_spoke2_Red,'Default',1,1))
        self.step.genStep("Verification of hub doesn't advertise routes learned from other region C Hubs with Hub in own region A")
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.RegionC_spoke1_default,'Default',1,1,**{'peername': RegionA_hub2_name}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.RegionC_spoke2_default,'Default',1,1,**{'peername': RegionA_hub2_name}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.RegionC_hub_default,'Default',1,1,**{'peername': RegionA_hub2_name}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.static_nw[3],'Default',1,1,**{'peername': RegionA_hub2_name}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.bgp_learned_route_default_sp,'Default',1,1,**{'peername': RegionA_hub2_name}))

        self.step.genStep("Validate routes in Red VRF".format(self.sps[self.regionA_hub1]['name']))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.RegionA_spoke_Red,'Red',**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.RegionA_hub2_Red,'Red',**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.RegionC_spoke2_Red,'Red',**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.static_nw[0],'Red',**{'state': 'UP', 'metric' : '50', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.static_nw[1],'Red',**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionA_hub1],self.bgp_learned_route_red_sp,'Red',**{'state': 'UP', 'metric' : '70'}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.RegionA_spoke_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.RegionA_hub2_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.RegionC_spoke1_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.RegionC_spoke2_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.RegionC_hub_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.static_nw[2],'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.static_nw[3],'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.bgp_learned_route_default_sp,'Red',1,1))
        self.step.genStep("Verification of hub doesn't advertise routes learned from other region C Hubs with Hub in own region A")
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.RegionC_spoke2_Red,'Red',1,1,**{'peername': RegionA_hub2_name}))
        assert_false(self.verify_routes(self.sps[self.regionA_hub1],self.static_nw[0],'Red',1,1,**{'peername': RegionA_hub2_name}))



        self.step.genStep("Validate route learning in appliance : {}".format(self.sps[self.regionC_hub]['name']))
        self.step.genStep("Validate routes in default VRF".format(self.sps[self.regionC_hub]['name']))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.RegionA_spoke_default,**{'state': 'UP','metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.RegionA_hub2_default,**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.RegionA_hub1_default,**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.RegionC_spoke1_default,**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.RegionC_spoke2_default,**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.RegionC_hub_default,**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.static_nw[2],**{'state': 'UP','metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.static_nw[3],**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.bgp_learned_route_default_sp,**{'state': 'UP','metric' : '70'}))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.static_nw[0],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.static_nw[1],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.RegionA_spoke_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.RegionA_hub2_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.RegionC_spoke2_Red,'Default',1,1))
        self.step.genStep("Validate routes in Red VRF".format(self.sps[self.regionC_hub]['name']))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.RegionA_spoke_Red,'Red',**{'state': 'UP','metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.RegionA_hub2_Red,'Red',**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.RegionC_spoke2_Red,'Red',**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.static_nw[0],'Red',**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.static_nw[1],'Red',**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_hub],self.bgp_learned_route_red_sp,'Red',**{'state': 'UP', 'metric' : '120'}))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.RegionA_spoke_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.RegionA_hub2_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.RegionA_hub1_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.RegionC_spoke1_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.RegionC_spoke2_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.RegionC_hub_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.static_nw[2],'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.static_nw[3],'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_hub],self.bgp_learned_route_default_sp,'Red',1,1))



        self.step.genStep("Validate route redistribution over BGP by appliance:{}".format(self.sps[self.regionC_spoke2]['name']))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_default_vr))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.RegionA_hub1_default))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.RegionA_hub2_default))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.RegionC_hub_default))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.RegionC_spoke1_default))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.RegionC_spoke2_default))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.static_nw[2]))
        assert_true(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.static_nw[3]))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.RegionA_hub2_Red,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.RegionA_spoke_Red,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.RegionC_spoke2_Red,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.bgp_learned_route_red_sp,1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.static_nw[0],1,1))
        assert_false(self.verify_VR_routes(self.vrs[self.vr_ix_d],self.static_nw[1],1,1))
        self.step.genStep("Validate route learning in appliance : {}".format(self.sps[self.regionC_spoke2]['name']))
        self.step.genStep("Validate routes in default VRF".format(self.sps[self.regionC_spoke2]['name']))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionA_spoke_default,**{'state': 'UP','metric' : '150'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionA_hub1_default,**{'state': 'UP','metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionA_hub2_default,**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionC_spoke1_default,**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionC_spoke2_default,**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionC_hub_default,**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.static_nw[2],**{'state': 'UP', 'metric' : '150'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.static_nw[3],**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.bgp_learned_route_default_sp,**{'state': 'UP', 'metric' : '70'}))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.static_nw[0],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.static_nw[1],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionA_hub2_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionA_spoke_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionC_spoke2_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.bgp_learned_route_red_sp,'Default',1,1))
        self.step.genStep("Validate routes in Red VRF".format(self.sps[self.regionC_spoke2]['name']))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionA_hub2_Red,'Red',**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionA_spoke_Red,'Red',**{'state': 'UP', 'metric' : '150'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionC_spoke2_Red,'Red',**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.static_nw[0],'Red',**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.static_nw[1],'Red',**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke2],self.bgp_learned_route_red_sp,'Red',**{'state': 'UP', 'metric' : '170'}))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionA_spoke_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionA_hub1_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionA_hub2_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionC_spoke1_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionC_spoke2_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.RegionC_hub_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.static_nw[2],'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.static_nw[3],'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke2],self.bgp_learned_route_default_sp,'Red',1,1))



        self.step.genStep("Validate route learning in appliance : {}".format(self.sps[self.regionC_spoke1]['name']))
        self.step.genStep("Validate routes in default VRF".format(self.sps[self.regionC_spoke1]['name']))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionA_spoke_default,**{'state': 'UP','metric' : '150'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionA_hub1_default,**{'state': 'UP','metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionA_hub2_default,**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionC_spoke1_default,**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionC_spoke2_default,**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionC_hub_default,**{'state': 'UP', 'metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.static_nw[2],**{'state': 'UP', 'metric' : '150'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.static_nw[3],**{'state': 'UP','metric' : '50'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.bgp_learned_route_default_sp,**{'state': 'UP', 'metric' : '120'}))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.static_nw[0],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.static_nw[1],'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionA_hub2_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionA_spoke_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionC_spoke2_Red,'Default',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.bgp_learned_route_red_sp,'Default',1,1))
        self.step.genStep("Validate routes in Red VRF".format(self.sps[self.regionC_spoke1]['name']))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionA_hub2_Red,'Red',**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionA_spoke_Red,'Red',**{'state': 'UP', 'metric' : '150'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionC_spoke2_Red,'Red',**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.static_nw[0],'Red',**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.static_nw[1],'Red',**{'state': 'UP', 'metric' : '100'}))
        assert_true(self.verify_routes(self.sps[self.regionC_spoke1],self.bgp_learned_route_red_sp,'Red',**{'state': 'UP', 'metric' : '170'}))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionA_spoke_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionA_hub1_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionA_hub2_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionC_spoke1_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionC_spoke2_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.RegionC_hub_default,'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.static_nw[2],'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.static_nw[3],'Red',1,1))
        assert_false(self.verify_routes(self.sps[self.regionC_spoke1],self.bgp_learned_route_default_sp,'Red',1,1))

    def after(self):
        self.step.genStep("Clear configuration")
        self.clear_bgp(VR=self.vrs[self.vr_ix_d])
        self.clear_bgp(VR=self.vrs[self.vr_ix_r])
        self.step.genStep("Clear BGP configuration on Appliance")
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_d],'','Red')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'')
        self.DeleteBGPNeighbor(self.sps[self.sp_ix_r],'','Red')
        self.DisableBGP(self.sps[self.sp_ix_d])
        self.DisableBGP(self.sps[self.sp_ix_d],'Red')
        self.DisableBGP(self.sps[self.sp_ix_r])
        self.DisableBGP(self.sps[self.sp_ix_r],'Red')


