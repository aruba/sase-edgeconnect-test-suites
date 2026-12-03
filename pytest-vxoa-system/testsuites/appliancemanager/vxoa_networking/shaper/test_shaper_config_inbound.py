import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.TestAppMgmtShaperConfigInbd
]
class TestAppMgmtShaperConfigInbd(unittest.TestCase):
    """
    sel-860:Verify all shaper setting about inbound can be changed and saved.
    author:bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def __apply(self):
        #Verify buttons cancel and apply are all enabled.
        assert_true(self.btn_apply.is_enabled() and self.btn_cancel.is_enabled())
        #Click button apply and wait the waiting-dailog is invisable.
        self.btn_apply.click(0.2)
        self.shaper.waitWaitingDialogInvisiable()
        #Verify the successful message is given.
        assert_true(self.shaper.be.text(ui_name=self.shaper.el['text apply_success']).is_displayed())
        #Verify buttons cancel and apply are all disabled.
        assert_true(not self.btn_apply.is_enabled() and not self.btn_cancel.is_enabled())
        
    def __delInbdShaper(self):
        spsession = session.Appliance(ApMgmGlobals.getAppliance())
        cmd_wan0 = 'no shaper inbound wan0'
        cmd_wan = 'no shaper inbound wan'
        cmd_lan0 = 'no shaper inbound lan0'
        spsession.execute(cmd_wan0)
        spsession.execute(cmd_wan)
        spsession.execute(cmd_lan0)
        spsession.execute('write memory')
        spsession.close()
        
    def test_AppMgmtShaperConfigInbd(self):
        self.step.genStep('Delete all inbound shaper in cli.')
        self.__delInbdShaper()
        
        self.shaper = shaper = Shaper()
        el = shaper.el
        rest_wan = 'wan'
        self.wan = wan = el['text interface_default']
        wan0 = el['text interface_wan0']
        sec_btn_ctn = shaper.be.icon(attr=el['icon btn_ctn']).xpath
        self.btn_apply = shaper.be.button(ui_name=el['button apply'], section=sec_btn_ctn)
        self.btn_cancel = shaper.be.button(ui_name=el['button cancel'], section=sec_btn_ctn)
        
        self.step.genStep('Add a new shaper for inbound.')
        btn_inbd = shaper.be.button(ui_name=el['button def_inbound'])
        btn_inbd.click(0.5)
        btn_add_shp = shaper.be.button(ui_name=el['button def_add_shaper'])
        btn_add_shp.click(0.5)
        self.__apply()
        
        self.step.genStep('Modify Wan Max Bandwidth.')
        self.sec_inbd = sec_inbd = shaper.be.icon(attr=el['icon cmn_block']).xpath
        self.max_bw = max_bw = applianceGet(RestURL.SCALARS)['maxWanBandwidth']
        wan_mbw_val = str(random.randint(1,max_bw))
        ipb_dwm = shaper.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=sec_inbd, axes='following')
        ipb_dwm.set(wan_mbw_val)
        
        self.step.genStep('Modify Dynamic Rate Control.')
        max_ibl = applianceGet(RestURL.SCALARS)['maxRxTargetBandwidth']
        shaper.be.checkbox(ui_name=el['checkbox edrc'], section=sec_inbd).set(True)
        
        self.step.genStep('Modify Traffic Class.')
        tn_id = random.randint(1,10)
        td = [genRandomChar('alphabet',8), str(random.randint(1,10)), str(random.randint(1,100)), str(random.randint(1,10000)), str(random.randint(1,100)), str(random.randint(1,1000000))]
        shaper.tb.select(row=str(tn_id))
        shaper.tb.set(value={el['table hdr_tn']:td[0], el['table hdr_pri']:td[1], el['table hdr_min_mb']:td[2], el['table hdr_ew']:td[3], el['table hdr_max_mb']:td[4], el['table hdr_mwt']:td[5]})
        
        self.step.genStep('Apply and verify all the setting are changed through checking REST URL and web UI.')
        self.__apply()
        wan_mbw_val_fmt = '{:,}'.format(int(wan_mbw_val))
        assert_equal(wan_mbw_val_fmt, ipb_dwm.value)
        web_td = shaper.tb.data([el['table hdr_tn'], el['table hdr_pri'], el['table hdr_min_mb'], el['table hdr_ew'], el['table hdr_max_mb'], el['table hdr_mwt']])[tn_id-1]
        assert_equal(td, web_td)
        rest_dt = getShaperByRestURL(direction='inbound')[rest_wan]
        for tc in rest_dt['traffic-class']:
            if tc[0] == str(tn_id):
                rest_shp = [tc[1], tc[2], tc[3], tc[6], tc[7], tc[10]]
                break
        assert_equal(td, rest_shp)
        assert_equal(wan_mbw_val, str(rest_dt['max_bw']))
        
        self.step.genStep('Add a new shaper %s and change table data of one entry.' % wan0)
        btn_add_shp.click(0.5)
        crt_shaper_sec = shaper.be.icon(attr=el['icon dialog_crt_shp']).xpath
        shaper.be.select(ui_name=el['select shaper_name'], section=crt_shaper_sec).set(wan0)
        shaper.be.button(ui_name=el['button add'], section=crt_shaper_sec).click(0.5)
        tn_id = random.randint(1,10)
        td = [genRandomChar('alphabet',8), str(random.randint(1,10)), str(random.randint(1,100)), str(random.randint(1,10000)), str(random.randint(1,100)), str(random.randint(1,1000000))]
        shaper.tb.select(row=str(tn_id))
        shaper.tb.set(value={el['table hdr_tn']:td[0], el['table hdr_pri']:td[1], el['table hdr_min_mb']:td[2], el['table hdr_ew']:td[3], el['table hdr_max_mb']:td[4], el['table hdr_mwt']:td[5]})
        web_td = shaper.tb.data([el['table hdr_tn'], el['table hdr_pri'], el['table hdr_min_mb'], el['table hdr_ew'], el['table hdr_max_mb'], el['table hdr_mwt']])[tn_id-1]
        
        self.step.genStep('Apply and verify all the setting are changed through checking REST URL and web UI.')
        self.__apply()
        web_td = shaper.tb.data([el['table hdr_tn'], el['table hdr_pri'], el['table hdr_min_mb'], el['table hdr_ew'], el['table hdr_max_mb'], el['table hdr_mwt']])[tn_id-1]
        assert_equal(td, web_td)
        for tc in getShaperByRestURL(direction='inbound')[wan0]['traffic-class']:
            if tc[0] == str(tn_id):
                rest_shp = [tc[1], tc[2], tc[3], tc[6], tc[7], tc[10]]
                break
        assert_equal(td, rest_shp)
        
        self.step.genStep('Change any setting of this page.')
        ipb_dwm.set(random.randint(1,applianceGet(RestURL.SCALARS)['maxWanBandwidth']))
        tn_id = random.randint(1,10)
        web_td = shaper.tb.data([el['table hdr_tn'], el['table hdr_pri'], el['table hdr_min_mb'], el['table hdr_ew'], el['table hdr_max_mb'], el['table hdr_mwt']])[tn_id-1]
        td = [genRandomChar('alphabet',8), random.randint(1,10), random.randint(1,100), random.randint(1,10000), random.randint(1,100), random.randint(1,1000000)]
        shaper.tb.select(row=str(tn_id))
        shaper.tb.set(value={el['table hdr_tn']:td[0], el['table hdr_pri']:td[1], el['table hdr_min_mb']:td[2], el['table hdr_ew']:td[3], el['table hdr_max_mb']:td[4], el['table hdr_mwt']:td[5]})
        
        self.step.genStep('Click cancel and verify every is restored.')
        self.btn_cancel.click()
        assert_equal(wan_mbw_val_fmt, ipb_dwm.value)
        assert_equal(web_td, shaper.tb.data([el['table hdr_tn'], el['table hdr_pri'], el['table hdr_min_mb'], el['table hdr_ew'], el['table hdr_max_mb'], el['table hdr_mwt']])[tn_id-1])
        
    def tearDown(self):
        try:
            self.step.genStep('Restore all setting of inbound shaper.')
            self.shaper.be.select(ui_name=self.shaper.el['select shaper_name'], section=self.sec_inbd).set(self.wan)
            self.shaper.be.checkbox(ui_name=self.shaper.el['checkbox edrc'], section=self.sec_inbd).set(False)
            self.shaper.be.inputbox(ui_name=self.shaper.el['inputbox def_wan_max_bw'], section=self.sec_inbd, axes='following').set(self.max_bw)
            self.__apply()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('Delete all inbound shaper in cli.')
            spsession = session.Appliance(ApMgmGlobals.getAppliance())
            cmd_wan0 = 'no shaper inbound %s' % self.shaper.el['text interface_wan0']
            cmd_wan = 'no shaper inbound wan'
            spsession.execute(cmd_wan0)
            spsession.execute(cmd_wan)
            spsession.execute('write memory')
            spsession.close()
            Sel().quit()

