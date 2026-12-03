from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re

class SystemVrfBioMapUsecasesTemp(SystemVxoaVRFTemp, FlowsHelpers):
    """
    This is a VRF template for BIO Map use cases

    author: Natasha
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        #'''
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.init()
        self.step.genInfo("Completed Initial setup")

    def createBIO_vrf(self, BIOdetail=None,count=1):
        self.step.genStep("Creating overlays")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        bioID = []
        if BIOdetail is None:
            for i in range(1,count+1):
                overlay = "Overlay_Testol0"+"%s" % i
                BIOdetail = {'name': "Testol0"+"%s" % i,
                                  'wanPorts': {"primary": ['1', '2'], "backup": []},
                                  'boostTraffic': True,
                                  'overlayFallbackOption': '1',
                                  'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                                     "localBreakout": {"primary": ["2"], "backup": []}},
                                  'match': {
                                      "overlayAcl": "{\"data\":{\"%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % overlay}}

                ol_id = self.gmsrest.addOverlay(BIOdetail)
                bioID.append(ol_id)
                self.step.genInfo("Overlays created %s" % i)
                self.gmsrest.addApplyOverlays(overlayid=ol_id)
        else:
            for overlay in BIOdetail:
                ol_id = self.gmsrest.addOverlay(overlay)
                #self.step.genInfo("Overlays created %s" % i)
                self.gmsrest.addApplyOverlays(overlayid=ol_id)
                bioID.append(ol_id)
        return bioID

    def get_segOverlay(self):
       self.step.genInfo("Fetching existing segments ")
       segments = getGmsRestSession(GmsRestURL.VRF_SEGMENTS_Overlays)
       return segments

    def verify_segOverlay(self, segOverlay):
        '''
        :param segOverlay:Seg Id: BIOS included (0:2,2:2)
        :return:
        For given segment (Ex Red) if 1 BIO is included the value for seg id will be 2 pow 1
        -- If 2 BIOs are included for Seg Red the value for seg will be 2 pow 2
        -- If 7 BIOs are included for Seg Red the value for seg will be 2 pow 7
        '''
        overlaysCount = len(getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG))
        for segments in segOverlay:
            if overlaysCount == 1:
                assert_equal(segOverlay[segments],2)
            if overlaysCount == 2:
                assert_equal(segOverlay[segments], 6)
            if overlaysCount == 7:
                assert_equal(segOverlay[segments], 254)

    def skipOverlay(self,seg,ol_id):
        overlaydata = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        overlayCOunt = len(overlaydata)
        segment_data = self.get_segOverlay()
        if overlayCOunt == 1:
            self.step.genInfo("Cannot Skip only avilable BIO")
            return
        if overlayCOunt == 7:
            segment_data[seg] = 254 - pow(2,ol_id)
        if overlayCOunt == 2:
            segment_data[seg] = 6 - pow(2,ol_id)
        if overlayCOunt == 3:
            segment_data[seg] = 14 - pow(2, ol_id)
        if overlayCOunt == 4:
            segment_data[seg] = 30 - pow(2, ol_id)
        if overlayCOunt == 5:
            segment_data[seg] = 62 - pow(2, ol_id)
        if overlayCOunt == 6:
            segment_data[seg] = 126 - pow(2, ol_id)
        postGmsRestSession(GmsRestURL.VRF_SEGMENTS_Overlays, segment_data)

    def IncludeOverlay(self,seg):
        overlaydata = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG)
        overlayCOunt = len(overlaydata)
        segment_data = self.get_segOverlay()
        if overlayCOunt == 1:
            self.step.genInfo("Cannot Skip only avilable BIO")
            return
        if overlayCOunt == 7:
            segment_data[seg] = 254
        if overlayCOunt == 2:
            segment_data[seg] = 6
        if overlayCOunt == 3:
            segment_data[seg] = 14
        if overlayCOunt == 4:
            segment_data[seg] = 30
        if overlayCOunt == 5:
            segment_data[seg] = 62
        if overlayCOunt == 6:
            segment_data[seg] = 126
        postGmsRestSession(GmsRestURL.VRF_SEGMENTS_Overlays, segment_data)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.traffic_src_sess:
                src_sess.close()
            for dst_sess in self.traffic_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)







