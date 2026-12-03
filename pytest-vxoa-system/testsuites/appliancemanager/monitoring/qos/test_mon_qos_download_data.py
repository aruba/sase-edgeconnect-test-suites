import pytest
from api.common.apmgm_dependency import *
import csv,io

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monqos,
    pytest.mark.TestMonQoSDownloadData
]
class TestMonQoSDownloadData(unittest.TestCase):
    """
    sel-665:Verify the "Download Data" button works correctly.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = MonQoS()
        self.ls_downloads = 'ls ~/Downloads/*.csv'
        self.rm_downloads = 'rm -rf ~/Downloads/*.csv'
        self.cat_downloads = 'cat ~/Downloads/*.csv'
        self.dscp_name = 'dscpStats.csv'
        self.tc_name = 'trafficClassStats.csv'
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        
    def test_monQoSDownloadData(self):
        self.step.genStep('Generate a flow and wait for 60 seconds.')
        self.tgs = createAllTgInfos()
        pinging(self.tgs[0], self.tgs[1])
        time.sleep(60)
        pingAbort(self.tgs[0])
        clearAllTgInfos(self.tgs)
        
        for view,dtl in list({self.page.el['button def_dscp']:[self.page.dscp_tb, self.dscp_name, RestURL.DSCP_STATS], 
                         self.page.el['button def_tc']:[self.page.tc_tb, self.tc_name, RestURL.TRAFFIC_CLASS_STATS]}.items()):
            self.step.genStep('Switch to "%s" view.' % view)
            self.page.be.button(ui_name=view).click()
            self.page.waitWaitingDialogInvisiable()
            self.step.genStep('Click on Refresh button.')
            self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
            self.page.waitWaitingDialogInvisiable()
            self.step.genStep('Verify data is populated in the table.')
            assert_true(dtl[0].data())
            self.step.genStep('Clear Downloads directory first.')
            self.sel_session.execute(self.rm_downloads)
            rest_data = selColumns(self.page.parseRest(applianceGet(dtl[2])), [0, -3, -2, -1])
            self.step.genStep('Click on "%s" button.' % self.page.el['button def_download'])
            self.page.be.button(ui_name=self.page.el['button def_download']).click(10)
            self.step.genStep('Verify file "%s" is downloaded.' % dtl[1])
            files = self.sel_session.execute(self.ls_downloads).split()
            assert_equal(len(files), 1)
            files = os.path.basename(files[0])
            self.step.genInfo('Exp: %s, act: %s.' % (dtl[1], files))
            assert_equal(dtl[1], files)
            self.step.genStep('Verify file data is consistent with that from Rest URL "%s."' % dtl[2])
            time.sleep(3)
            file_data = selColumns([row for row in csv.reader(io.StringIO(self.sel_session.execute(self.cat_downloads)))], [0, -3, -2, -1])
            self.step.genInfo('File data: %s, rest data: %s.' % (file_data, rest_data))
            list(map(lambda x: assert_true(x in file_data), rest_data))
            
    def tearDown(self):
        try:
            self.sel_session.execute(self.rm_downloads)
            self.sel_session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
