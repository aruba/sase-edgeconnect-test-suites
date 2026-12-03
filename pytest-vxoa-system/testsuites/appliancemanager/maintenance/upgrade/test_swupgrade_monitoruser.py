import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.swupgrade,
    pytest.mark.test_swupgrade_monitoruser,
    pytest.mark.monitoruser
]
class TestSWUpgradeMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not make any change in Software Upgrade page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitoruser"][0], self.drive_data["monitoruser"][1]))
            
    def test_swupgrade_monitoruser(self):
        up = Upgrade()
        time.sleep(5)
        self.step.genStep("Verify the monitor user can not switch partition.")
        up.be.button(ui_name=up.el['button def_switch_partition']).click(1)
        up.waitWaitingDialogInvisiable(10)
        err_msg = up.be.el['common_element']['text no_permission']
        up.be.text(ui_name=err_msg).is_displayed()
        up.be.icon(attr=up.be.el['common_element']['icon delete_icon'], section=err_msg, comment='Close').click(1)
        
        self.step.genStep("Verify the monitor user can not reboot the system.")
        up.be.button(ui_name=up.el['button def_reboot']).click(1)
        up.be.button(ui_name=up.el['button def_reboot'],section=up.el['section reboot']).click(1)
        up.be.text(ui_name=up.be.el['common_element']['text no_permission']).is_displayed()
        
        self.step.genStep("Switch to '{}' view and verify the monitor user can not upload image.".format(up.el['button def_local_file']))
        fn = 'image-0.0.0.0_51155.img'
        sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
        sel_session.execute(self.drive_data['touch_img'][0] % fn)
        up.be.button(ui_name=up.el['button def_local_file']).click(1)
        image_path = '/tmp/{}'.format(fn)
        up.be.uploadfile(ui_name=up.el['button def_upload_image']).set(image_path)
        time.sleep(2)
        assert_true(up.be.text(ui_name=fn, section=up.be.icon(attr=up.el['icon upload_fail'],comment='Upload fail').xpath).is_displayed())
        sel_session.execute(self.drive_data['rm_cmd'][0])
        sel_session.close()
        
        self.step.genStep("Switch to '{}' view and enter the image URL.".format(up.el['button def_url']))
        up.be.button(ui_name=up.el['button def_url']).click(1)
        image_url = self.drive_data['image_url'][0] + fn
        up.be.inputbox(ui_name=up.el['inputbox image_url']).set(image_url)
        up.be.button(ui_name=up.el['button def_install']).click(5)
        assert_true(up.be.text(ui_name=err_msg).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
