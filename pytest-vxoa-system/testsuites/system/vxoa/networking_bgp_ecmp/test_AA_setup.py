import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_AA_setup_ecmp,
    pytest.mark.bgp_ecmp
]
class test_AA_setup(SystemVxoaBGPCFD, TestCase):
    '''
    #Update appliance deployment profile
    #Configure and assign BIO
    #Update subshare routemap to allow all src proto
    #Modify rp filter on tg and enable ipv4 forwarding

    author: vnatarajan
    '''
    def init(self):
        self.vr_names=[]
        # self.tg_names=[]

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
        #jkumar;newly added on 12 jul 23 as they are not presistent on tg's reboot
        self.step.genStep("Enabling rp filter to lose mode and enabling forward")
        self.tgs[1]['tgsess'].execute("sysctl -w net.ipv4.ip_forward=1")
        self.tgs[2]['tgsess'].execute("sysctl -w net.ipv4.ip_forward=1")
        self.tgs[3]['tgsess'].execute("sysctl -w net.ipv4.ip_forward=1")

        self.tgs[1]['tgsess'].execute("sysctl -w net.ipv4.conf.all.rp_filter=2")
        self.tgs[2]['tgsess'].execute("sysctl -w net.ipv4.conf.all.rp_filter=2")
        self.tgs[3]['tgsess'].execute("sysctl -w net.ipv4.conf.all.rp_filter=2")

