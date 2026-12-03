import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.dnscache,
    pytest.mark.test_mondnscache_refresh
]
class TestMonDnsCacheRefresh(unittest.TestCase):
    """
    sel-1214:verify the refresh button in "DNS cache" page
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = MonDnsCache()
        
    def test_mondnscache_refresh(self):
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
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
        
        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        time.sleep(120)
        assert_equal(self.page.be.icon(attr=self.page.el['icon refresh_min_msg']).text, '2 mins')
        self.step.genStep('Click on "Refresh " button and verify the refresh message.')
        self.page.be.button(ui_name=self.page.el['button def_refresh'],ignore_hidden=True).click(2)
        assert_equal(self.page.be.icon(attr=self.page.el['icon refresh_min_msg']).text, '')
        
        current_data = str(self.page.tb.data(columns =[self.page.el['table def_domain']]))
        assert_true("www.baidu.com" in current_data)
        self.step.genStep('Post data from tgb.')
        self.tgs[1]['tgsess'].execute("ping www.google.com -c 5")
        self.step.genStep("check the page if data is showed as expected")
        self.page.be.button(ui_name=self.page.el['button def_refresh'],ignore_hidden=True).click(3)
        second_data = self.page.tb.data(columns = [self.page.el['table def_domain']])
        assert_true(["www.google.com"] in second_data)

    def tearDown(self):
        try:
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
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

