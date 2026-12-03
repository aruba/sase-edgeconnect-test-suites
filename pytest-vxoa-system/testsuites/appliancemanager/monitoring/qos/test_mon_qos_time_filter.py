import pytest
from api.common.apmgm_dependency import *
import copy

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monqos,
    pytest.mark.TestMonQoSTimeFilter
]
class TestMonQoSTimeFilter(unittest.TestCase):
    """
    sel-664:Verify the time filter works correctly.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = MonQoS()
    
    def test_monQoSTimeFilter(self):
        self.step.genStep('Generate a flow and wait for 60 seconds.')
        self.tgs = createAllTgInfos()
        pinging(self.tgs[0], self.tgs[1], self.drive_data['ping_params'][0])
        time.sleep(60)
        
        self.step.genStep('Click on Refresh button.')
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
        self.page.waitWaitingDialogInvisiable()

        time.sleep(2)
        self.step.genStep('Verify entries are displayed in table.')
        assert_true(self.page.tb.data())
        
        for view,tb in list({self.page.el['button def_dscp']:[self.page.dscp_tb,[self.page.el['table dscp_dscp'], self.page.el['table dscp_tt']]], 
                        self.page.el['button def_tc']:[self.page.tc_tb, [self.page.el['table tc_tc'], self.page.el['table tc_tt']]]}.items()):
            self.step.genStep('Switch to "%s" view.' % view)
            self.page.be.button(ui_name=view).click()
            self.page.waitWaitingDialogInvisiable()
            for i,flt in enumerate([self.page.el['button def_1hr'], self.page.el['button def_12hr'], self.page.el['button def_24hr'], self.page.el['button def_7d'], self.page.el['button def_30d']]):
                self.step.genStep('Click on filter "%s".' % flt)
                self.page.be.button(ui_name=flt).click()
                self.page.waitWaitingDialogInvisiable()
                if i == 0: cur_tf = tb[0].data(columns=tb[1])
                self.step.genStep('Verify the table data in next time frame contains the data in current time frame.')
                next_tf = tb[0].data(columns=tb[1])
                self.step.genInfo('Current time frame: %s, next time frame: %s.' % (cur_tf, next_tf))
                list(map(lambda x: assert_true(x in next_tf), cur_tf))
                cur_tf = copy.copy(next_tf)
        
    def tearDown(self):
        try:
            pingAbort(self.tgs[0])
            clearAllTgInfos(self.tgs)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
