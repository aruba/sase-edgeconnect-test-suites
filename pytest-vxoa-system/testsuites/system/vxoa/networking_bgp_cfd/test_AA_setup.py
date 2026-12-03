import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_AA_setup1,
    pytest.mark.bgp_cfd_nonvrf
]
class test_AA_setup(SystemVxoaBGPCFD, TestCase):
    '''
    #Update appliance deployment profile
    #Configure and assign BIO
    #Update subshare routemap to allow all src proto
    #Enable subnet sharing of all Segment

    author: vnatarajan
    '''

    def test_AA_setup(self):
        self.removeBIO()
        self.set_label()
        logging.info('Wait 60 sec for config push')
        time.sleep(60)
        self.update_deployment_profile(self.sps[0]) 
        self.update_deployment_profile(self.sps[1])
        self.createBIO()
        self.applyBIO()
        self.subshare_rtmap_default={'default_rtmap_to_subsh': {'map_type': 'subshare-out', 'self': 'default_rtmap_to_subsh', 'prio': {'65505': {'comment': '', 'set': {'action': 'permit'}, 'self': 65505, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'local'}}, '65535': {'comment': '', 'set': {'action': 'permit'}, 'self': 65535, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'bgp'}}, '65525': {'comment': '', 'set': {'action': 'permit'}, 'self': 65525, 'enabled': True, 'gms_marked': False, 'match': {'src_proto': 'ospf'}}}}}

        for i,v in enumerate(self.sps):
            self.step.genStep('Configure subnet share routemap on appliance: {}'.format(v['name']))
            self.ConfigureSubnetShareRoutemap(i,self.subshare_rtmap_default)
            self.ConfigSubnetshare(v)

