from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from api.common.vrcli import *

class SystemVrfCDPTemp(SystemVxoaVRFTemp):
    """
    This is a VRF template for CDP testcases
    author: D.Daneswari
    """

    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.app_name, self.app_iface = self.drive_data['appliance']
        self.vr_name, self.vr_iface = self.drive_data['vr']
        self.vrsession = createVRSessions(self.vr_name)[0]
        self.spsession = ApplianceSession(ApMgmGlobals.getApplianceByIndex(self.app_name))
        self.init() # Testcase specific init will override this

    def configure_cdp_onapp(self,mode="disable"):
        """
        To enable/disable CDP onn appliance
        :param mode:enable/disable
        :return:
        """
        self.spsession.execute("en")
        self.spsession.execute("conf t")
        if mode=="disable":
            self.spsession.execute("interface %s cdp disable" % self.app_iface)
            #self.spsession.execute("cdp disable")
            self.spsession.execute("discoveryd disable")
        elif mode=='enable':
            #self.spsession.execute("cdp enable")
            self.spsession.execute("discoveryd enable")
            self.spsession.execute("interface %s cdp enable"%self.app_iface)
            self.spsession.execute("show cdp neighbors")
        logging.info("cdp on appliance " + mode + "d")
        self.spsession.execute("exit")

    def configure_cdp_onvr(self,mode="disable"):
        """
        To enable/disable CDP on VR
        :param mode:enable/disable
        :return:
        """
        self.vrsession.execute("conf t")
        if mode=="disable":
            self.vrsession.execute("interface %s" % self.vr_iface)
            self.vrsession.execute("no cdp enable")
            self.vrsession.execute("exit")
            self.vrsession.execute("no cdp run")
        elif mode=='enable':
            self.vrsession.execute("cdp run")
            self.vrsession.execute("interface %s" % self.vr_iface)
            self.vrsession.execute("cdp enable")
            self.vrsession.execute("exit")
        self.vrsession.execute("exit")
        logging.info("cdp on VR "+ mode + "d")
        self.vrsession.execute("show cdp interface "+ self.vr_iface)

    def verify_cdp(self):
        """
        To verify VR entry in appliance.
        :return:bool
        """
        self.spsession.execute("conf t")
        res = self.spsession.execute("show cdp neighbors")
        self.spsession.execute("exit")
        if self.app_iface in res:
            return True
        return False

    def config_iface_onvr(self, mode="enable"):
        """
        To make VR interface up/down
        :param mode:enable/disable
        :return:
        """
        self.vrsession.execute("conf t")
        self.vrsession.execute("interface "+ self.vr_iface)
        if mode == "disable":
            self.vrsession.execute("shutdown")
        elif mode == "enable":
            self.vrsession.execute("no shutdown")
        logging.info("Interface "+ self.vr_iface +" "+mode + "d")
        self.vrsession.execute("exit")
        self.vrsession.execute("exit")

    def configure_lldp_onapp(self,mode="disable"):
        """
        To enable/disable LLDP onn appliance
        :param mode:enable/disable
        :return:
        """
        self.spsession.execute("en")
        self.spsession.execute("conf t")
        if mode=="disable":
            self.spsession.execute("interface %s lldp disable" % self.app_iface)
            self.spsession.execute("discoveryd disable")
        elif mode=='enable':
            self.spsession.execute("discoveryd enable")
            self.spsession.execute("interface %s lldp enable"%self.app_iface)
            self.spsession.execute("show lldp neighbors")
        logging.info("lldp on appliance " + mode + "d")
        self.spsession.execute("exit")

    def configure_lldp_onvr(self,mode="disable"):
        """
        To enable/disable LLDP on VR
        :param mode:enable/disable
        :return:
        """
        self.vrsession.execute("conf t")
        if mode=="disable":
            self.vrsession.execute("interface %s" % self.vr_iface)
            self.vrsession.execute("no lldp trasmit")
            self.vrsession.execute("no lldp receive")
            self.vrsession.execute("exit")
            self.vrsession.execute("no lldp run")
        elif mode=='enable':
            self.vrsession.execute("lldp run")
            self.vrsession.execute("interface %s" % self.vr_iface)
            self.vrsession.execute("lldp trasmit")
            self.vrsession.execute("lldp receive")
            self.vrsession.execute("exit")
        self.vrsession.execute("exit")
        logging.info("lldp on VR "+ mode + "d")
        self.vrsession.execute("show lldp interface "+ self.vr_iface)

    def verify_lldp(self):
        """
        To verify VR entry in appliance.
        :return:bool
        """
        self.spsession.execute("conf t")
        res = self.spsession.execute("show lldp neighbors")
        self.spsession.execute("exit")
        if self.app_iface in res:
            return True
        return False

    def verify_lldp_on_vr(self):
        """
        To verify app entry in VR.
        :return:bool
        """
        res = self.vrsession.execute("show lldp neighbors")
        if self.app_iface in res:
            return True
        return False

    def verify_cdp_on_vr(self):
        """
        To verify app entry in vr.
        :return:bool
        """
        res = self.vrsession.execute("show cdp neighbors")
        if self.app_iface in res:
            return True
        return False

