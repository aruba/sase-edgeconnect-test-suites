import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_aa_avc_setup_tg
]
class test_aa_avc_setup_tg(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-xxxx:Add TP tables rules in TGA and wanem
    author: ntiwari
    """
    def test_aa_avc_setup_tg(self):
        self.tga['tgsess'].execute('modprobe iptable_nat')
        self.tga['tgsess'].execute('echo 1 > /proc/sys/net/ipv4/ip_forward')
        self.tga['tgsess'].execute('iptables -t nat -A POSTROUTING -o eth0 -s 0.0.0.0/0 -d 0.0.0.0/0 -j MASQUERADE')
        self.tga['tgsess'].execute('iptables-save')
        self.tga['tgsess'].execute('service iptables restart')
        time.sleep(30)
        self.wanemsession.execute('modprobe iptable_nat')
        self.wanemsession.execute('echo 1 > /proc/sys/net/ipv4/ip_forward')
        self.wanemsession.execute('iptables -t nat -A POSTROUTING -o eth0 -s 0.0.0.0/0 -d 0.0.0.0/0 -j MASQUERADE')
        self.wanemsession.execute('iptables-save')
        self.wanemsession.execute('service iptables restart')
        time.sleep(30)

    def tearDown(self):
        try:
            closeWanemCliSession(self.wanemsession)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
