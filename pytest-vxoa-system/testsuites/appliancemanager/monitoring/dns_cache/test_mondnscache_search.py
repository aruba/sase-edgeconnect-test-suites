import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.dnscache,
    pytest.mark.test_mondnscache_search
]
class TestMonDnsCacheSearch(VxoaTableSearchTemp,unittest.TestCase):
    """
    sel-1208: Verify Search can filter correctly -- Monitoring dns cache page
    author: zzhou
    """
    def init(self):
        self.page = MonDnsCache()
        self.search_columns = [self.page.el['table def_domain']]
        
    def before(self):
        self.tgs = createSpecificTgInfos(["tga", "tgb"])
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        
        self.tgs[0]['tgsess'].execute(("sed -i 's/" + lab_credentials.get('ip_2922') + "/" + lab_credentials.get('ip_0385') + "/g' /etc/resolv.conf"))
        self.tgs[1]['tgsess'].execute(("sed -i 's/" + lab_credentials.get('ip_2922') + "/" + lab_credentials.get('ip_0385') + "/g' /etc/resolv.conf"))

        app_a_name =self.sps[0]['name'].upper()
        app_b_name = self.sps[1]['name'].upper()
        self.step.genInfo(app_a_name)
        self.spb_route = genRandomChar('alphabet', 5)
        self.route_name = genRandomChar('alphabet', 5)
        
        tunnel_a =self.page.getTunnelList(other_app='no')[0]
        tunnel_b = self.page.getTunnelList(other_app='yes')[0]
        
        testbed = GmsTestGlobals.getTestbed()
        self.spa_ipa = testbed.testbed['parameters']['TG1_DPIP']
        self.step.genStep("configure in appliance spa to add 'one lan route'")
        self.spsessions[0].execute(("subnet 0.0.0.0/0 nexthop %s dir from-wan") % self.spa_ipa)
        self.spsessions[0].execute(("subnet 0.0.0.0/0 nexthop %s metric 51") % self.spa_ipa)
                
        self.step.genStep("configure in two appliance,running configure in spa firstly")
        self.spsessions[0].execute("route-map %s 10 match matchstr application:dns" % self.route_name)
        self.spsessions[0].execute("route-map %s 10 set tunnel %s if-down pass-through" % (self.route_name,tunnel_a))
        self.spsessions[0].execute("route-map %s 20 match matchstr protocol:icmp" % self.route_name)
        self.spsessions[0].execute("route-map %s 20 set tunnel %s if-down pass-through" % (self.route_name,tunnel_a))
        self.spsessions[0].execute("route-map %s activate" % self.route_name)
        
        self.step.genStep("configure in two appliance,running configure in spb ")      
        self.spsessions[1].execute("route-map %s 10 match matchstr application:dns" % self.spb_route)
        self.spsessions[1].execute("route-map %s 10 set tunnel %s if-down pass-through" % (self.spb_route, tunnel_b))
        self.spsessions[1].execute("route-map %s 20 match matchstr protocol:icmp" % self.spb_route)
        self.spsessions[1].execute("route-map %s 20 set tunnel %s if-down pass-through" % (self.spb_route,tunnel_b))
        self.spsessions[1].execute("route-map %s activate" % self.spb_route)

        self.tgs[1]['tgsess'].execute("ping www.baidu.com -c 5")
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(10)
        
    def restore(self):
        self.spsessions[0].execute("route-map map1 activate")
        self.spsessions[0].execute("no route-map %s" % self.route_name)
        self.spsessions[0].execute(("no ip datapath route 0.0.0.0 /0 %s") % self.spa_ipa)
        self.spsessions[1].execute("route-map map1 activate")
        self.spsessions[1].execute("no route-map %s" % self.spb_route)  
        self.spsessions[0].close()
        self.spsessions[1].close()
        self.tgs[0]['tgsess'].execute(("sed -i 's/" + lab_credentials.get('ip_0385') + "/" + lab_credentials.get('ip_2922') + "/g' /etc/resolv.conf"))
        self.tgs[1]['tgsess'].execute(("sed -i 's/" + lab_credentials.get('ip_0385') + "/" + lab_credentials.get('ip_2922') + "/g' /etc/resolv.conf"))
        self.tgs[0]['tgsess'].close()
        self.tgs[1]['tgsess'].close()
        
    def test_MonDnsCacheSearch(self):
        self.vxoaTableSearchTemp()
