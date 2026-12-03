import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.shaper,
    pytest.mark.TestAppMgmtConfShaperCancel
]
class TestAppMgmtConfShaperCancel(unittest.TestCase):
    """
    Verify functionality of 'Cancel' button
    author:yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.shaper = Shaper()
        self.shaper.deleteInterfaces()
        
    def test_AppMgmtConfShaperCancel(self):
        shaper = self.shaper
        el = shaper.el
        #wan0 = el['text interface_wan0']
        self.sec_outbd = sec_outbd = shaper.be.icon(attr=el['icon cmn_block'], num=2).xpath
        orig_tc = shaper.tb.data()
        orig_wan_mbw = shaper.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=sec_outbd).value
        orig_pt_mbw = shaper.be.inputbox(ui_name=el['text pass_through_shaped_traffic'], ignore_hidden=True, axes='following').value
        orig_ifs = shaper.be.select(ui_name=el['select shaper_name'], section=sec_outbd).options
        
        self.step.genStep('Change the values of two Max Bandwith randomly.')
        set_wan_mbw = random.randint(1, applianceGet(RestURL.SCALARS)['maxWanBandwidth'])
        set_drc_mbw = random.randint(0, set_wan_mbw)
        set_pt_mbw = random.randint(0, set_wan_mbw)
        shaper.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=sec_outbd).set(set_wan_mbw)
        shaper.be.inputbox(ui_name=el['text pass_through_shaped_traffic'], ignore_hidden=True, axes='following').set(set_pt_mbw)
        
        self.step.genStep('Edit/Add the values in the existing rows of the table for Name, Priority, Min Bandwidth (%), Max Bandwidth (%), Excess and Max Wait Time.')
        for i in range(1,11):
            shaper.tb.select(row=str(i))
            shaper.tb.set(value={el['table hdr_tn']:genRandomChar('alphabet',8), el['table hdr_pri']:random.randint(1,10), 
                          el['table hdr_min_mb']:random.randint(1,100), el['table hdr_ew']:random.randint(1,10000), el['table hdr_max_mb']:random.randint(1,100),
                          el['table hdr_mwt']:random.randint(1,1000000)})
                
        self.step.genStep('Add another new shaper interface.')
        btn_add_shp = shaper.be.button(ui_name=el['button def_add_shaper'], section=sec_outbd)
        btn_add_shp.click(0.5)
        crt_shaper_sec = shaper.be.icon(attr=el['icon dialog_crt_shp_out']).xpath
        shaper.be.button(ui_name=el['button add'], section=crt_shaper_sec).click(0.5)
        
        self.step.genStep('Check the Status of "Apply" and "Cancel" buttons. Both the buttons should be enabled.')
        assert_true(shaper.be.button(ui_name=el['button apply'], section=shaper.be.icon(attr=el['icon btn_ctn']).xpath).is_enabled())
        assert_true(shaper.be.button(ui_name=el['button cancel'], section=shaper.be.icon(attr=el['icon btn_ctn']).xpath).is_enabled())
        
        self.step.genStep('Click on "Cancel" button.')
        shaper.be.button(ui_name=el['button cancel'], section=shaper.be.icon(attr=el['icon btn_ctn']).xpath).click(2)
        
        self.step.genStep('All the values are restored and new shaper interface are also disappeared.')
        cur_tc = shaper.tb.data()
        cur_wan_mbw = shaper.be.inputbox(ui_name=el['inputbox def_wan_max_bw'], section=sec_outbd).value
        cur_pt_mbw = shaper.be.inputbox(ui_name=el['text pass_through_shaped_traffic'], ignore_hidden=True, axes='following').value
        cur_ifs = shaper.be.select(ui_name=el['select shaper_name'], section=sec_outbd).options
        self.step.genInfo('cur_tc: %s, orig_tc: %s.' % (cur_tc, orig_tc))
        assert_true(assertRecordsEqual(cur_tc, orig_tc))
        self.step.genInfo('cur_wan_mbw: %s, orig_wan_mbw:%s.' % (cur_wan_mbw, orig_wan_mbw))
        assert_equal(cur_wan_mbw, orig_wan_mbw)
        self.step.genInfo('cur_pt_mbw: %s, orig_pt_mbw: %s.' % (cur_pt_mbw, orig_pt_mbw))
        assert_equal(cur_pt_mbw, orig_pt_mbw)
        self.step.genInfo('cur_ifs: %s, orig_ifs: %s.' % (cur_ifs, orig_ifs))
        assert_equal(cur_ifs, orig_ifs)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

