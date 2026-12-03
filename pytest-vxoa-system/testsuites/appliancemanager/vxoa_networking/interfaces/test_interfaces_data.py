import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking,
    pytest.mark.interfaces,
    pytest.mark.test_interfaces_data
]
class TestInterfacesData(unittest.TestCase):
    """
    Verify the interface data is correct for all deployment mode.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.app = ApMgmGlobals().getAppliance()
        
    def __verifyInterfaces(self):
        assert_true(Login().login())
        inf = ConfInterfaces()
        inf_rest = inf.parseInterfacesRest(applianceGet(RestURL.NETWORK_INTERFACES))[0]
        inf_webui = inf.htb.data()
        self.step.genInfo("WebUI: %s. RestAPI: %s." % (inf_webui, inf_rest))
        assert_true(assertRecordsEqual(inf_webui,inf_rest))
        Logout().logout()
    
    def test_InterfacesData(self):
        self.step.genStep("Verify interfaces data in bridge mode")
        self.__verifyInterfaces()
        self.step.genStep("Verify interfaces data in router mode")
        app_sess1 = ApplianceSession(self.app)
        assert_true(setSystemMode(app_sess1,"router"))
        app_sess1.close()
        self.__verifyInterfaces()
        self.step.genStep("Verify interfaces data in server mode")
        app_sess2 = ApplianceSession(self.app)
        assert_true(setSystemMode(app_sess2,"server"))
        app_sess2.close()
        self.__verifyInterfaces()
        
    def tearDown(self):
        try:
            app_sess = ApplianceSession(self.app)
            assert_true(setSystemMode(app_sess,"bridge"))
            app_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
