import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_multi_regions_bb_vrf_setup,
    pytest.mark.Multi_Region_Vrf
]
class test_multi_regions_bb_vrf_setup(SystemVxoaMultiRegionvrf, TestCase):
    """
    """

    def test_multi_regions_bb_vrf_setup(self):
        self.step.genStep('{}'.format(self.sps))
        self.add_segments()
        self.update_deployment_profile_vrf(self.sps[1],interfaces=self.drive_data['ecva3_interfaces'],labels=self.drive_data['ecva3_labels'],vrfs=self.drive_data['ecva3_vrfs']) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sps[7],interfaces=self.drive_data['ecva2_interfaces'],labels=self.drive_data['ecva2_labels'],vrfs=self.drive_data['ecva2_vrfs']) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        self.update_deployment_profile_vrf(self.sps[6],interfaces=self.drive_data['ecvc3_interfaces'],labels=self.drive_data['ecvc3_labels'],vrfs=self.drive_data['ecvc3_vrfs']) # This is called to set labels, vrfs, fwmodes and zones on interfaces
        #self.createBIO_vrf()
        #self.applyBIO(BIO='Catchall', sps=[self.sps[1], self.sps[7], self.sps[6]])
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

