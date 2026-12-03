import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.backuprestore,
    pytest.mark.test_AppMaintBrDownUpLoad
]
class Test_AppMaintBrDownUpLoad(unittest.TestCase):
    """
    Sel-642:Verify the backup entry can be downloaded and uploaded.
    author: bdong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
    
    def test_AppMaintBrDownUpLoad(self):
        self.br = br = BackupRestore()
        inactive_entry = random.choice([x for x in br.tb.data() if x[1] == 'false'])[0]
        self.step.genStep('Select an inactive backup entry randomly:"%s".' % inactive_entry)
        br.tb.select(inactive_entry)
        
        self.step.genStep('Verify buttons "%s" and "%s" are enabled.' % (br.el['button def_restore'], br.el['button def_download']))
        btn_restore = br.be.button(ui_name=br.el['button def_restore'])
        btn_download = br.be.button(ui_name=br.el['button def_download'])
        assert_true(btn_restore.is_enabled() and btn_download.is_enabled())
        
        self.step.genStep('Click button "%s".' % br.el['button def_download'])
        btn_download.click(20)
        
        self.step.genStep('Verify the backup file is downloaded to selenium server.')
        files = self.sel_session.execute('ls ~/Downloads/').split()
        assert_true(inactive_entry in files)
        
        self.new_name1 = new_name1 = genRandomChar('alphabet', 12)
        self.step.genStep('Rename backup file "%s" to "%s" in selenium server.' % (inactive_entry, new_name1))
        rn_cmd = 'mv ~/Downloads/%s  ~/Downloads/%s' % (inactive_entry, new_name1)
        self.sel_session.execute(rn_cmd)
        
        self.step.genStep('Copy the backup file from selenium server to local computer.')
        sel_svr = GmsTestGlobals.getSelServer()
        doScp(sel_svr['login'], sel_svr['password'], sel_svr['mgmt_addr'], '~/Downloads/', new_name1, True)
        
        self.step.genStep('Upload the file to appliance.')
        cur_path = os.getcwd()
        br.be.uploadfile(ui_name=br.el['button def_upload']).set(cur_path + ('/%s' % new_name1))
        
        self.step.genStep('Verify it can be uploaded successfully.')
        br.waitWaitingDialogInvisiable()
        assert_true(br.be.text(ui_name=br.el['text success_upload'] % new_name1).is_displayed())
        
        self.step.genStep('Verify the backup entry is added to the table and the status is false.')
        assert_true([new_name1, 'false'] in br.tb.data([br.el['table hdr_filename'], br.el['table hdr_active']]))
        
    def tearDown(self):
        try:
            self.step.genStep('Delete backup file in hosts.')
            self.sel_session.execute('rm %s' % self.new_name1)
            self.sel_session.close()
            if os.path.exists(self.new_name1):
                os.remove(self.new_name1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
