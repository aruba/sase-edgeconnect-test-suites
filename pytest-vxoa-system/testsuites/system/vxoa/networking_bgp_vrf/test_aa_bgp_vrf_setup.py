import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_aa_bgp_vrf_setup,
    pytest.mark.bgp_vrf,
    pytest.mark.bgp_phase1,
    pytest.mark.bgp_phase2,
    pytest.mark.bgp_cfd
]
class test_aa_bgp_vrf_setup(SystemVxoaBGPvrf, TestCase):
    '''
    #Add segment
    #Update appliance deployment profile
        ECVA:
        lan0  Red
        lan1  Default
        
        ECVB:
        lan0  Default
        lan1  Red
        lan2  Red
        lan3  Default
    #Configure and assign BIO
    #Update subshare routemap to allow all src proto
    #Enable subnet sharing of all Segment

    author: vnatarajan
    '''

    def init(self):
        self.vr_names=[]
        self.tg_names=[]

    def test_aa_bgp_vrf_setup(self):
        self.removeBIO()
        self.set_label()
        self.add_segments()
        self.update_deployment_profile_vrf(self.sps[0])
        self.update_deployment_profile_vrf(self.sps[1],interfaces=self.drive_data['ecvb_interfaces'],labels=self.drive_data['ecvb_labels'],vrfs=self.drive_data['ecvb_vrfs'])
        self.createBIO_vrf()
        self.applyBIO(BIO='Catchall', sps=[self.sps[0], self.sps[1]])
        segments=self.drive_data['all_segments']
        if 'Default' not in segments:
            segments.append('Default')
        self.subshare_rtmap_default={'default_rtmap_to_subsh': {'map_type': 'subshare-out', 'self': 'default_rtmap_to_subsh', 'prio': {'65505': {'comment': '', 'set': {'action': 'permit'}, 'self': 65505, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'local'}}, '65535': {'comment': '', 'set': {'action': 'permit'}, 'self': 65535, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'bgp'}}, '65525': {'comment': '', 'set': {'action': 'permit'}, 'self': 65525, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'ospf'}}}}}

        for i,v in enumerate(self.sps):
            self.step.genStep('Configure subnet share routemap on appliance: {}'.format(v['name']))
            self.ConfigureSubnetShareRoutemap(i,self.subshare_rtmap_default)
            for vrf in segments:
                self.step.genStep('Configure subnet share routemap on vrf: {}'.format(vrf))
                self.ConfigSubnetsharePerVRF(v,vrf)

