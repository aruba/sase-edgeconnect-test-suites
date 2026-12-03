import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.TracerouteVfrSetup,
    pytest.mark.traceroute_vrf
]
class test_aa_traceroute_vrf_setup(SystemVxoaBGPvrf, TestCase):
    """
    """

    def test_aa_traceroute_vrf_setup(self):
        self.removeBIO()
        self.set_label()
        self.add_segments()
        self.update_deployment_profile_vrf(self.sps[0]) 
        self.update_deployment_profile_vrf(self.sps[1])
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

