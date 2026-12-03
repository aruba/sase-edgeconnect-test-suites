import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.healthmaptab,
    pytest.mark.test_healthmaptab_threshold_settings_save_cancel
]
class TestHealthmapTabThresholdSettingsSaveCancel(unittest.TestCase):
    """
    sel-1382:Verify Threshold Settings can be saved and canceled.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = HealthmapTab()
        Menu().open(self.report.menu_nav[0],self.report.menu_nav[1])
    
    def test_HealthmapTabThresholdSettingsSaveCancel(self):
        self.step.genStep("Click on setting icon to open the '%s' dialog." % self.report.el['text ts_title'])
        self.report.be.icon(attr=self.report.el['icon image']).click(3)
        
        orig_ui = self.__getThreshold()
        set_ui = self.__setThreshold()
        
        self.step.genStep("Click on Cancel button.")
        self.report.be.button(ui_name=self.report.el['button ts_cancel']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify settings are restored.")
        restore_ui = self.__getThreshold()
        self.step.genInfo("Original: %s, restored: %s." % (orig_ui, restore_ui))
        assert_equal(orig_ui, restore_ui)
        
        set_ui = self.__setThreshold()
        
        self.step.genStep("Click on Close button.")
        self.report.be.button(ui_name=self.report.el['button ts_close']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Reopen the dialog.")
        self.report.be.icon(attr=self.report.el['icon image']).click(3)
        
        self.step.genStep("Verify settings are restored.")
        restore_ui = self.__getThreshold()
        self.step.genInfo("Original: %s, restored: %s." % (orig_ui, restore_ui))
        assert_equal(orig_ui, restore_ui)
        
        set_ui = self.__setThreshold()
        
        self.step.genStep("Click on Save button.")
        self.report.be.button(ui_name=self.report.el['button ts_save']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify msg '%s' is displayed." % self.report.el['text success'])
        assert_true(self.report.be.text(ui_name=self.report.el['text success']).is_displayed())
        
        self.step.genStep("Click on Close button.")
        self.report.be.button(ui_name=self.report.el['button ts_close']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify settings are saved via checking REST data.")
        rest = self.report.parseThresholdRest(getGmsRestSession(GmsRestURL.GMSCONFIG_HEALTH_THRESHOLD_CONFIG))
        self.step.genInfo("Loss ui: %s, rest: %s." % (set_ui[0], rest[0]))
        assert_equal(set_ui[0], rest[0])
        self.step.genInfo("Latency ui: %s, rest: %s." % (set_ui[1], rest[1]))
        assert_equal(set_ui[1], rest[1])
        self.step.genInfo("Jitter ui: %s, rest: %s." % (set_ui[2], rest[2]))
        assert_equal(set_ui[2], rest[2])
        self.step.genInfo("Alarms ui: %s, rest: %s." % (set_ui[3], rest[3]))
        assert_equal(set_ui[3], rest[3])
        
        self.step.genStep("Reopen the dialog.")
        self.report.be.icon(attr=self.report.el['icon image']).click(3)
        
        self.step.genStep("Verify settings remain.")
        saved_ui = self.__getThreshold()
        self.step.genInfo("Set: %s, saved: %s." % (set_ui, saved_ui))
        assert_equal(set_ui, saved_ui)
        
        self.step.genStep("Click on link '%s'." % self.report.el['text ts_restore'])
        self.report.be.text(ui_name=self.report.el['text ts_restore']).click(1)
        get_ui = self.__getThreshold()
        
        self.step.genStep("Click on Save button.")
        self.report.be.button(ui_name=self.report.el['button ts_save']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify msg '%s' is displayed." % self.report.el['text success'])
        assert_true(self.report.be.text(ui_name=self.report.el['text success']).is_displayed())
        
        self.step.genStep("Click on Close button.")
        self.report.be.button(ui_name=self.report.el['button ts_close']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify settings are saved via checking REST data.")
        rest = self.report.parseThresholdRest(getGmsRestSession(GmsRestURL.GMSCONFIG_HEALTH_THRESHOLD_CONFIG))
        self.step.genInfo("Loss ui: %s, rest: %s." % (get_ui[0], rest[0]))
        assert_equal(get_ui[0], rest[0])
        self.step.genInfo("Latency ui: %s, rest: %s." % (get_ui[1], rest[1]))
        assert_equal(get_ui[1], rest[1])
        self.step.genInfo("Jitter ui: %s, rest: %s." % (get_ui[2], rest[2]))
        assert_equal(get_ui[2], rest[2])
        self.step.genInfo("Alarms ui: %s, rest: %s." % (get_ui[3], rest[3]))
        assert_equal(get_ui[3], rest[3])
        
        self.step.genStep("Reopen the dialog.")
        self.report.be.icon(attr=self.report.el['icon image']).click(3)
        
        self.step.genStep("Verify settings remain.")
        restored_ui = self.__getThreshold()
        self.step.genInfo("Get: %s, restored: %s." % (get_ui, restored_ui))
        assert_equal(get_ui, restored_ui)
    
    def __getThreshold(self):
        self.step.genStep("Get current settings.")
        results = []
        results.append([float(x.get_attribute("value")) for x in self.report.be.icon(attr=self.report.el['icon ts_loss']).loc.find_elements_by_xpath(".//input")])
        results.append([float(x.get_attribute("value")) for x in self.report.be.icon(attr=self.report.el['icon ts_latency']).loc.find_elements_by_xpath(".//input")])
        results.append([float(x.get_attribute("value")) for x in self.report.be.icon(attr=self.report.el['icon ts_jitter']).loc.find_elements_by_xpath(".//input")])
        results.append([])
        for cb in [self.report.el['checkbox ts_critical'], self.report.el['checkbox ts_major'], self.report.el['checkbox ts_minor'], self.report.el['checkbox ts_warning']]:
            results[-1].append(self.report.be.checkbox(ui_name=cb).value)
        self.step.genInfo("Packet Loss, Latency, Jitter, Alarms: %s." % results)
        return results
        
    def __setThreshold(self):
        self.step.genStep("Drag sliders for 'Packet Loss' to set the range.")
        ui_loss = self.__dragSliders(self.report.el['text ts_packet_loss'], self.report.el['icon ts_loss'], 0.1, 5)
        self.step.genStep("Drag sliders for 'Latency' to set the range.")
        ui_latency = self.__dragSliders(self.report.el['text ts_latency'], self.report.el['icon ts_latency'], 20, 2000)
        self.step.genStep("Drag sliders for 'Jitter' to set the range.")
        ui_jitter = self.__dragSliders(self.report.el['text ts_jitter'], self.report.el['icon ts_jitter'], 20, 2000)
        self.step.genStep("Set random bool value for Alarms options.")
        options = [random.choice([True, False]), random.choice([True, False]), random.choice([True, False]), random.choice([True, False])]
        for i,cb in enumerate([self.report.el['checkbox ts_critical'], self.report.el['checkbox ts_major'], self.report.el['checkbox ts_minor'], self.report.el['checkbox ts_warning']]):
            self.step.genStep("Set Alarms '%s' as '%s'." % (cb, options[i]))
            self.report.be.checkbox(ui_name=cb).set(options[i])
        return [ui_loss, ui_latency, ui_jitter, options]
        
    def __dragSliders(self, name, sec, deviation, legend):
        width = self.report.be.icon(attr=self.report.el['icon ts_slider_range'],section=self.report.be.icon(attr=sec).xpath).loc.size['width']
        self.step.genInfo("Width: %s." % width)
        rg = sorted(random.sample(list(range(width)), 2)) # Random range based on slider width to set
        self.step.genInfo("Slider range: %s." % rg)
        slider1 = self.report.be.icon(attr=self.report.el['icon ts_slider'], num=1, section=self.report.be.icon(attr=sec).xpath).loc
        slider2 = self.report.be.icon(attr=self.report.el['icon ts_slider'], num=2, section=self.report.be.icon(attr=sec).xpath).loc
        self.report.be.action_chains.click_and_hold(slider1).move_by_offset(-width,0).release().perform()# Reset start slider
        self.report.be.action_chains.click_and_hold(slider2).move_by_offset(-width,0).release().perform()# Reset end slider
        self.report.be.action_chains.click_and_hold(slider2).move_by_offset(int(rg[1]),0).release().perform()
        self.report.be.action_chains.click_and_hold(slider1).move_by_offset(int(rg[0]),0).release().perform()
        act_range = [float(x.get_attribute("value")) for x in self.report.be.icon(attr=sec).loc.find_elements_by_xpath(".//input")]
        exp_range = [float(x)/width*legend for x in rg]
        self.step.genInfo("Exp range: %s, act range: %s." % (exp_range, act_range))
        assert_true(abs(act_range[0] - exp_range[0])<=deviation) # There will be a deviation between set range and ui range
        assert_true(abs(act_range[1] - exp_range[1])<=deviation)
        return act_range
    
    def tearDown(self):
        try:
            Sel().refresh()
            time.sleep(10)
            self.report.be.icon(attr=self.report.el['icon image']).click(3)
            self.report.be.text(ui_name=self.report.el['text ts_restore']).click(1)
            self.report.be.button(ui_name=self.report.el['button ts_save']).click()
            self.report.waitWaitingDialogInvisiable()
            self.report.be.button(ui_name=self.report.el['button ts_close']).click()
            self.report.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
