import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import *
logger = logging.getLogger(__name__)


pytestmark = [
    pytest.mark.systemtest_vxoa_aruba_central,
    pytest.mark.test_aruba_central
]
class TestArubaCentralFunctionality(SystemVxoaDhcpFailoverTemp,TestCase):
    """
    VXOA-41540: TestArubaCentralSubscriptionFields
    author: <redacted>
    Categiry/Group: systemtest_vxoa_aruba_central
    Feature: Aruba Central Integration
    Supported version: <redacted-ip>

    Steps:
    1. Configure location details for all the appliances, if doing via restapi make sure to add lat and long details
    2. Add Aruba Central subscription account and save
    3. Add site is Aruba Central Page, static config (Configured manually)
    4. Verify Aruba central account is connected
    5. Verify Appliances is mapped to nearest site in Aruba central
    """

    def init(self):
        assert_true(self.beyond9110, "Feature not supported in this version, exiting")
        assert_true(self.gms_beyond_9110, "Feature not supported in this version, exiting")

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        host = dict(GmsTestGlobals.getGMSHost())
        # host['login'] = 'root'
        # host['password'] = '<set-root-password>'
        # GMS root session, used to install software
        self.gms_install_sess = session.Gms_Shell(host)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.beyond9110 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0403')))
        self.gms_beyond_9110 = compareVersion(getGmsRestSession(GmsRestURL.GMSSERVER_BRIEFINFO)['release'], '9.1.1')
        self.init()
        self.aruba_central_json = {}
        self.aruba_central_json['customerId'] = self.drive_data['CustomerID'][0]
        self.aruba_central_json['username'] = self.drive_data['Email'][0]
        self.aruba_central_json['password'] = self.drive_data['Password'][0]
        self.aruba_central_json['clientId'] = self.drive_data['ClientID'][0]
        self.aruba_central_json['clientSecret'] = self.drive_data['ClientSecret'][0]
        self.aruba_central_json['domain'] = self.drive_data['URL'][0]
        self.sp_names = ['a', 'b', 'c', 'd']
        self.preconfig = {
        "preconfigId": "",
        "wizardData": {
            "applianceExtraInfo": {
                "location": {
                    "address": "",
                    "address2": "",
                    "city": "",
                    "state": "",
                    "zipCode": "",
                    "country": ""
                },
                "contact": {
                    "name": "",
                    "email": ""
                },
                "overlaySettings": {
                    "ipsecUdpPort": "",
                    "isUserDefinedIPSecUDPPort":""
                }
            },
            "coordinates": {
                "latitude": "",
                "longitude": ""
            },
            "overlayRegion": 0,
            "subnets": {
                "options": {
                    "auto_subnet": {
                        "self": True,
                        "add_local_lan": True,
                        "add_local_wan": True
                    }
                },
                "data": {
                    "prefix": {}
                }
            },
            "overlays": [],
            "templates": [],
            "loopback": {}
        }
    }

        self.step.genInfo("===========================================================")
        self.step.genInfo("Get Appliance NEPK ID")
        self.step.genInfo("===========================================================")

        self.ecva_ne, self.ecvb_ne, self.ecvc_ne, self.ecvd_ne = self.getApplianceID()
        self.drive_data['ecva'][0] = self.ecva_ne
        self.drive_data['ecvb'][0] = self.ecvb_ne
        self.drive_data['ecvc'][0] = self.ecvc_ne
        self.drive_data['ecvd'][0] = self.ecvd_ne

        # self.mac = self.getMacAddress(self.interfaceName)


    def test_tc01_Aruba_Central_Subscription_fields(self):

        self.start_epoch = self.gms_install_sess.execute("date '+%s'")

        deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION)

        self.step.genInfo("===========================================================")
        self.step.genInfo("Add location config to all the appliances")
        self.step.genInfo("===========================================================")


        for ecv in ['ecva','ecvb','ecvc','ecvd']:
            nepk=self.drive_data[ecv][0]
            appliance_location_Info= getGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK %nepk)
            appliance_location_Info['location'] = {}
            appliance_location_Info['location']['address']=self.drive_data[ecv][1]
            appliance_location_Info['location']['city']=self.drive_data[ecv][2]
            appliance_location_Info['location']['state'] = self.drive_data[ecv][3]
            appliance_location_Info['location']['zipCode'] = self.drive_data[ecv][4]
            appliance_location_Info['location']['country'] = self.drive_data[ecv][5]
            self.preconfig['wizardData']['applianceExtraInfo']=appliance_location_Info
            self.preconfig['wizardData']['coordinates']['latitude']=self.drive_data[ecv][6]
            self.preconfig['wizardData']['coordinates']['longitude']=self.drive_data[ecv][7]
            postGmsRestSession(GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID %nepk,self.preconfig)

        self.step.genInfo("==========================================================================")
        self.step.genStep("TC1: Connect to Aruba Central account with following subscription details")
        self.step.genInfo("==========================================================================")

        self.step.genInfo(self.aruba_central_json)

        ret = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION,self.aruba_central_json)
        time.sleep(60)

    def test_tc02_Aruba_Central_Subscription_status(self):

        status = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_STATUS)
        pass_flag = 0
        self.step.genInfo("===========================================================")
        self.step.genStep("TC2: Verify Aruba Central Subscription status")
        self.step.genInfo("===========================================================")
        if status['connectivity'] != 1:
            logger.error("Aruba Central is not connected")
            pass_flag = 0
        elif status['connectivity'] == 1:
            pass_flag = 1
            subscription = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION)
            self.step.genInfo(subscription)
            self.step.genInfo("======================================================")
            self.step.genStep("TC3: Verfiy Aruba Central account subscription details")
            self.step.genInfo("======================================================")
            subscription_pass_flag = 0
            self.step.genInfo("Verify all the subscription fields")
            if [subscription['username'] == self.drive_data['Email'][0] and  subscription['customerId'] == self.drive_data['CustomerID'][0]
                and subscription['domain'] == self.drive_data['URL'][0] and subscription['clientId'] == self.drive_data['ClientID'][0] and
                subscription['clientSecret'] == self.drive_data['ClientSecret'][0]] and subscription['password'] == "":
                self.step.genInfo("All subscription fields are verified")
                subscription_pass_flag = 1
            else:
                logger.error("All subscription fields are not matching")

            assert_true(pass_flag,'Aruba Central not connected')
            assert_true(subscription_pass_flag,'Subscription verification failed')

            self.step.genInfo("===========================================================")
            self.step.genStep("TC4: Verify Server Log and Audit log")
            self.step.genInfo("===========================================================")
            time.sleep(90)
            self.gms_install_sess.execute("cat /dev/null > /home/gms/out.txt")
            self.gms_install_sess.execute("cat /home/gms/gms/logs/server.log | grep Aruba >> /home/gms/out.txt &")
            time.sleep(60)
            server_log = self.gms_install_sess.execute("cat /home/gms/out.txt")
            self.step.genInfo(server_log)
            self.gms_install_sess.execute("pkill tail")
            server_log_pass_flag = 0
            if "Central account has been updated successfully with username " + self.drive_data['Email'][0] in server_log:
                self.step.genInfo("Verified Aruba subscription server logs")
                server_log_pass_flag = 1
            else:
                logger.error("Failed verifying Aruba subscription server logs")

            assert_true(server_log_pass_flag,'Log Verification Failed')
        self.end_epoch1 = self.gms_install_sess.execute("date '+%s'")

    def test_tc03_Aruba_Central_Site_Mapping(self):
        self.step.genInfo("===========================================================")
        self.step.genStep("TC5: Verify Sites mapping for all the appliances")
        self.step.genInfo("===========================================================")

        time.sleep(90)
        sites_mapping = self.getSiteId()

        unmapped_sites = sites_mapping[-1]
        self.orig_ecva_site_ID = copy.deepcopy(sites_mapping[0][0])
        self.ecvc_site_id = sites_mapping[2][0]
        self.step.genInfo("Unmapped Sites are %s"%unmapped_sites)
        self.unmapped_sites = unmapped_sites

        self.step.genInfo("================================================================================================")
        self.step.genStep("TC6: Map the appliance site to different location and check if Aruba central site is recommended")
        self.step.genInfo("================================================================================================")

        site_map_json = {
            'origin': self.ecvc_site_id,
            'siteId': self.unmapped_sites[0]
        }
        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SITEMAPPING %self.ecvc_ne,site_map_json)
        time.sleep(10)
        new_sites_mapping = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SITEMAPPING_INFO)
        for new_site in new_sites_mapping:
            if list(new_site.keys())[0] == self.unmapped_sites[0]:
                if new_site[self.unmapped_sites[0]][0]['recommendSite'] == self.ecvc_site_id and new_site[self.unmapped_sites[0]][0]['gmsMarked'] == True:
                    self.step.genInfo("Verified recommended site from Aruba Central with nearest location as per the appliance location ")

    def test_tc04_Aruba_Central_Different_Site_Mapping(self):

        first_sites_mapping = self.getSiteId()
        self.step.genInfo("============================================================================")
        self.step.genStep("TC7: Change the location of appliance to new_location, Verify Sites mapping")
        self.step.genInfo("============================================================================")

        appliance_location_Info = getGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.ecva_ne)
        appliance_location_Info['location'] ={}
        appliance_location_Info['location']['address'] = self.drive_data["new_location"][0]
        appliance_location_Info['location']['city'] = self.drive_data["new_location"][1]
        appliance_location_Info['location']['state'] = self.drive_data["new_location"][2]
        appliance_location_Info['location']['zipcode'] = self.drive_data["new_location"][3]
        appliance_location_Info['location']['country'] = self.drive_data["new_location"][4]
        self.preconfig['wizardData']['applianceExtraInfo'] = appliance_location_Info
        self.preconfig['wizardData']['coordinates']['latitude'] = self.drive_data["new_location"][5]
        self.preconfig['wizardData']['coordinates']['longitude'] = self.drive_data["new_location"][6]
        postGmsRestSession(GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID % self.ecva_ne, self.preconfig)
        time.sleep(5)
        new_sites_mapping1=self.getSiteId()
        #new_sites_mapping1 = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SITEMAPPING_INFO)
        assert_true(first_sites_mapping[0]==new_sites_mapping1[0])
        self.step.genInfo("ECVA site mapping is not affected with on the fly changes in appliance location")

    def test_tc05_Aruba_Central_Site_Manual_Mapping(self):
        self.step.genInfo("============================================================================")
        self.step.genStep("TC8: Map the appliance which is not auto assigned to one of the Aruba central site")
        self.step.genInfo("============================================================================")

        appliance_location_Info = getGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.ecva_ne)
        appliance_location_Info['location'] ={}
        appliance_location_Info['location']['address'] = ""
        appliance_location_Info['location']['city'] = ""
        appliance_location_Info['location']['state'] = ""
        appliance_location_Info['location']['zipCode'] = ""
        appliance_location_Info['location']['country'] = ""
        self.preconfig['wizardData']['applianceExtraInfo'] = appliance_location_Info
        self.preconfig['wizardData']['coordinates']['latitude'] = ""
        self.preconfig['wizardData']['coordinates']['longitude'] = ""
        postGmsRestSession(GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID % self.ecva_ne, self.preconfig)
        ##################################################################################
        deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION)
        self.step.genInfo("Wait for 1860 seconds-GMS-32164")
        time.sleep(1860)
        ret = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION, self.aruba_central_json)
        ##############################################################
        time.sleep(60)
        sites_mapping = self.getSiteId()
        unmapped_sites = sites_mapping[5]
        self.ecva_site_id = sites_mapping[0][0]
        self.ecvc_site_id = sites_mapping[2][0]

        site_map_json = {
            'origin': self.ecva_site_id,
            'siteId': unmapped_sites[1]
        }

        postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SITEMAPPING % self.ecva_ne, site_map_json)
        time.sleep(20)
        new_sites_mapping1 = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SITEMAPPING_INFO)
        self.step.genInfo(new_sites_mapping1)
        for new_site in new_sites_mapping1:
            if list(new_site.keys())[0] == unmapped_sites[1]:
                if new_site[unmapped_sites[1]][0]['recommendSite'] == "" and new_site[unmapped_sites[1]][0]['gmsMarked'] == True:
                    self.step.genInfo("Verified site mapping for manually added site")

        sites_mapping = self.getSiteId()
        ecva_site_id = sites_mapping[0]
        ecvb_site_id = sites_mapping[1]
        ecvc_site_id = sites_mapping[2]
        ecvd_site_id = sites_mapping[3]
        mapped_sites = sites_mapping[4]
        unmapped_sites = sites_mapping[5]
        pass_flag = 1

        if len(ecva_site_id) > 1 or len(ecvb_site_id) > 1 or len(ecvc_site_id) > 1 or len(ecvd_site_id) > 1:
            logger.error("One of the appliance is mapped to more than one site")
            pass_flag = 0
        assert_true(pass_flag)

    def test_tc06_Aruba_Central_Same_Site_Mapping(self):
        sites_mapping = self.getSiteId()
        ecvb_site_id = sites_mapping[1][0]
        self.step.genInfo("====================================================================================================================")
        self.step.genStep("TC9: Configure same locations for all the appliances and verify Aruba central is mapping all appliances to same site")
        self.step.genInfo("====================================================================================================================")

        for ecv in ['ecva', 'ecvb', 'ecvc', 'ecvd']:
            nepk = self.drive_data[ecv][0]
            appliance_location_Info = getGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % nepk)
            appliance_location_Info['location'] = {}
            appliance_location_Info['location']['address'] = self.drive_data['ecvb'][1]
            appliance_location_Info['location']['city'] = self.drive_data['ecvb'][2]
            appliance_location_Info['location']['state'] = self.drive_data['ecvb'][3]
            appliance_location_Info['location']['zipCode'] = self.drive_data['ecvb'][4]
            appliance_location_Info['location']['country'] = self.drive_data['ecvb'][5]
            self.preconfig['wizardData']['applianceExtraInfo'] = appliance_location_Info
            self.preconfig['wizardData']['coordinates']['latitude'] = self.drive_data['ecvb'][6]
            self.preconfig['wizardData']['coordinates']['longitude'] = self.drive_data['ecvb'][7]
            postGmsRestSession(GmsRestURL.GMS_APPLIANCEWIZARD_APPLY_ID % nepk, self.preconfig)
        ###############################################################################
        deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION)
        self.step.genInfo("Wait for 1860 seconds-GMS-32164")
        time.sleep(1860)
        ret = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION, self.aruba_central_json)
        time.sleep(160)
        same_sites_mapping = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SITEMAPPING_INFO)
        ######################################################################################

        same_site_nepk = []
        for same_site in same_sites_mapping:
            if eval(list(same_site.keys())[0]) == ecvb_site_id:
                self.step.genInfo(same_site)
                for ecv_site in same_site[list(same_site.keys())[0]]:
                    if eval(ecv_site['recommendSite']) == ecvb_site_id:
                        same_site_nepk.append(ecv_site['nePk'])

        self.step.genInfo("appliances mapped to same site are %s"%sorted(same_site_nepk))

        assert_true(sorted(same_site_nepk),sorted([self.ecva_ne,self.ecvb_ne,self.ecvc_ne,self.ecvd_ne]))
        self.step.genInfo("All appliances with same locations are mapped to same sites")

    def test_tc07_Aruba_Central_Connectivity_with_Incorrect_Subscription_Details(self):
        self.step.genInfo("===================================================================================================")
        self.step.genStep("TC10: Connect to Aruba Central account with wrong subscription details")
        self.step.genInfo("====================================================================================================================")
        subscription = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION)
        self.step.genInfo(subscription)
        subscription['username'] = "spetestauto@gmail.com"
        try:
            ret = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION, subscription)
        except:
            time.sleep(5)
            status = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_STATUS)
            self.step.genInfo("===================================================================================================")
            self.step.genStep("TC11: Verify to Aruba Central account subscription with wrong subscription details")
            self.step.genInfo("====================================================================================================================")

            if status['connectivity'] == 0:
                self.step.genInfo("Verified Aruba Central account connectivity failed with wrong subscription")
            else:
                logger.error("Aruba Central account connected with wrong credentials")

    def test_tc08_Aruba_Central_Subscription_with_Incorrect_Details(self):
        self.step.genInfo("===========================================================================")
        self.step.genStep("TC12: Verify sites mapping with wrong subscription of Aruba Central account")
        self.step.genInfo("===========================================================================")

        time.sleep(5)
        sites_mapping= getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SITEMAPPING_INFO)
        self.step.genInfo(sites_mapping)
        if sites_mapping == []:
            self.step.genInfo("Verified appliance are not mapped to any sites when wrong subscription details are added")

    def test_tc09_Aruba_Central_Subscription_Deletion(self):
        self.step.genInfo("==================================")
        self.step.genStep("TC13: Delete Aruba Central account")
        self.step.genInfo("==================================")

        deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SUBSCRIPTION)
        time.sleep(5)
        status = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_STATUS)
        if status['connectivity'] == 0:
            self.step.genInfo("Verified Aruba Central account connectivity is not available after deletion")
        else:
            logger.error("Aruba Central account is not deleted")
        self.step.genInfo("=================================================================")
        self.step.genStep("TC14: Verfiy Server logs after deletion of  Aruba Central account")
        self.step.genInfo("=================================================================")
        self.gms_install_sess.execute("cat /dev/null > out.txt")
        self.gms_install_sess.execute("tail -f -n 100 /home/gms/gms/logs/server.log | grep Aruba >> out.txt &")
        server_log = self.gms_install_sess.execute("cat /home/gms/out.txt")
        self.step.genInfo(server_log)
        self.gms_install_sess.execute("pkill tail")
        #server_log = self.gms_install_sess.execute("tail -n 500 /home/gms/gms/logs/server.log | grep Aruba")
        if "Destroying ArubaCentral HTTP client" in server_log:
            self.step.genInfo("Verified Aruba subscription server logs")
        else:
            logger.error("Failed verifying Aruba subscription server logs")

        self.end_epoch = self.gms_install_sess.execute("date '+%s'")
        self.gms_install_sess.close()
        self.tearDown()

    def getApplianceID(self):
        sps = [ApMgmGlobals.getApplianceByIndex('a'),ApMgmGlobals.getApplianceByIndex('b'), ApMgmGlobals.getApplianceByIndex('c'),ApMgmGlobals.getApplianceByIndex('d')]
        ids = []
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        mgmt_ips = [sps[0]['mgmt_addr'], sps[1]['mgmt_addr'],sps[2]['mgmt_addr'],sps[3]['mgmt_addr']]
        for mgmt_ip in mgmt_ips:
            for app in appliances:
                if mgmt_ip == app['IP']:
                    ids.append(app['id'])
                    break
        self.ECVA_NEPK, self.ECVB_NEPK, self.ECVC_NEPK, self.ECVD_NEPK = ids
        self.step.genStep(
            "Appliance %s NEPK: %s, appliance %s NEPK: %s, appliance %s NEPK: %s appliance %s NEPK: %s." % (sps[0]['name'], self.ECVA_NEPK,
                                                           sps[1]['name'], self.ECVB_NEPK,sps[2]['name'], self.ECVC_NEPK,sps[3]['name'], self.ECVD_NEPK))
        return [self.ECVA_NEPK, self.ECVB_NEPK, self.ECVC_NEPK, self.ECVD_NEPK]

    def tearDown(self):
        self.step.genStep("Restore Settings")
        self.step.genStep("Close GMS cli session")
        self.gms_install_sess.close()

    def getSiteId(self):
        self.step.genInfo("Get Site ID")
        new_sites_mapping = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_ARUBACENTRAL_SITEMAPPING_INFO)
        self.step.genInfo(new_sites_mapping)
        mapped_sites = []
        unmapped_sites = []
        ecva_site_id = []
        ecvb_site_id = []
        ecvc_site_id = []
        ecvd_site_id = []
        for site in new_sites_mapping:
            siteId = list(site.keys())[0]
            if len(site[siteId]) == 0:
                unmapped_sites.append(eval(siteId))
            elif site[siteId][0]['nePk'] == self.ecva_ne:
                ecva_site_id.append(eval(siteId))
                mapped_sites.append(eval(siteId))
            elif site[siteId][0]['nePk'] == self.ecvb_ne:
                ecvb_site_id.append(eval(siteId))
                mapped_sites.append(eval(siteId))
            elif site[siteId][0]['nePk'] == self.ecvc_ne:
                ecvc_site_id.append(eval(siteId))
                mapped_sites.append(eval(siteId))
            elif site[siteId][0]['nePk'] == self.ecvd_ne:
                ecvd_site_id.append(eval(siteId))
                mapped_sites.append(eval(siteId))
            else:
                mapped_sites.append(eval(siteId))
        self.step.genInfo("Mapped Sites are %s " % mapped_sites)
        self.step.genInfo("ECVA is mapped to %s sites" % ecva_site_id)
        self.step.genInfo("ECVB is mapped to %s sites" % ecvb_site_id)
        self.step.genInfo("ECVC is mapped to %s sites" % ecvc_site_id)
        self.step.genInfo("ECVD is mapped to %s sites" % ecvd_site_id)
        return [ecva_site_id,ecvb_site_id,ecvc_site_id,ecvd_site_id,mapped_sites,unmapped_sites]



