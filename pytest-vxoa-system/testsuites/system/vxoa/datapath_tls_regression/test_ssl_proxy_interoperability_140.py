import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import re
import base64
import lab_credentials

pytestmark = [
    pytest.mark.systemtest_vxoa_tls,
    pytest.mark.datapath_tls_regression_proxy,
    pytest.mark.test_ssl_proxy_Interoperability_140,
    pytest.mark.skip()
]
class TestSSLSaaSProxyFunctional140(SystemVxoaSSLProxyTrafficTemp, TestCase):
    """
    VXOA-45390: Verify SSL traffic optimization with one appliance running on 8.1.8 and other on 8.1.9
    author: ytan
    Disabled this case because of downgrade version can't be rebooted successfully
    """
    def init(self):
        self.test_type = "Functional"
        self.generate_certificate_command = "openssl req -x509 -md5 -nodes -days 365 -newkey rsa:1024 -keyout key.pem -out csr.pem"
        self.status_list = []
        self.before()

    def __reboot_appliance(self):
        self.spsessions[1].execute('wr m')
        self.spsessions[1].execute('reboot')
        session.waitForAppliancesToReboot([self.spsessions[1]])
        time.sleep(50)

    def __getVersionRegExString(self):
        return "\d+\.\d+\.\d+\.\d+_\d+[p]?"

    def __getLatestReleaseImageVersion(self, branch):
        ''' This method gets the latest build vertime.sleep(3)sion for a specified branch
            It assumes that builds are located at labtools.
            Branch is major and minor revision separated by .
            For example, branch can be "5.2" or "0.0" or "trunk"

        '''
        url = "http://mi3/builds/releases/"
        resp = urllib.request.urlretrieve(url)
        with open(resp[0]) as f:
            content = f.readlines()

        patt = re.compile(self.__getVersionRegExString())
        matches = patt.findall(str(content))
        unique_matches = list(set(matches))
        unique_matches.sort()
        prefix = branch
        if (branch == "trunk"):
            prefix = "0.0.0.0"

        patt = re.compile(prefix.replace(".", "\\."))
        matchedBuild = None
        for build in unique_matches:
            # find the last entry which matches the prefix
            # that is the latest build for that branch
            if (patt.match(build) is not None):
                # match - remember it
                matchedBuild = build

        if matchedBuild is not None:
            return re.findall(self.__getVersionRegExString(), matchedBuild)[0]
        else:
            raise Exception("Unable to find a matching build...")

    def prepareCertificate(self, upload_cert = True):
        self.step.genStep('Generate SSL certificate and key file with openSSL command "openssl req -x509 -sha1 -nodes -days 365 -newkey rsa:2048 -keyout key.pem -out csr.pem" and load the cert and key file to the appliances.')
        self.tga['tgsess'].execute("mkdir %s" % self.ssl_dir)
        self.tga['tgsess'].execute("cd %s" % self.ssl_dir)
        self.tga['tgsess'].execute("rm -rf *")
        #                          "openssl req -x509 -sha -nodes -days 365 -newkey rsa:2048 -keyout key.pem -out csr.pem"
        self.tga['tgsess'].execute('%s -subj "/C=US/ST=CA/O=Ecorg Systems/CN=server-tga/emailAddress=<redacted-email>"' % self.generate_certificate_command)
        if self.passphrase != "":
            self.tga['tgsess'].execute(self.passphrase)
            self.tga['tgsess'].execute(self.passphrase)

        self.tga['tgsess'].execute("ls -lt *.pem")

        self.step.genStep('The general pre-requisites of the above section are adhered.')
        self.step.genInfo('Copy certificate file to local directory')
        os.system("sshpass -p %s scp root@%s:%s/*.pem /tmp" % (lab_credentials.get('root_password'), self.tga["mgmt_addr"], self.ssl_dir))

        if upload_cert:
            self.step.genInfo('Upload certificate files to appliances')
            self.installSslCertificates()

    def installAppliance(self, version):
        self.image_url = "http://mi3/builds/releases/%s/image-%s.zip"

        image_url = self.image_url % (version, version)
        UpgradeAppliance.upgrade_func(self.spsessions[1], version, image_url, is_ec = True)

    def __getPreviousVersion(self):
        version_array = self.orig_version.split("_")[0].split(".")
        if int(version_array[3]) >= 1:
            version_array[3] = str(int(version_array[3]) - 1)
            return ".".join(version_array[:4])
        elif int(version_array[2]) >= 1:
            version_array[2] = str(int(version_array[2]) - 1)
            return ".".join(version_array[:3])
        else:
            version_array[1] = str(int(version_array[1]) - 1)
            version_array[2] = "9"
            return ".".join(version_array[:3])

    def before(self):
        #Create acl on both appliance: Match everything
        #Create overlay: overlay_1.png
        #Configure appliance spa. remvoe lan1, set wan1 with Stateful+SNAT
        #Configure opt with tcp and ssl acc
        #Configure route policy on spb route Office365 to overlay
        #Configure Saas Enable, Build-in Cerf, Office365 selected
        #Configure wanem2 post route and port forward
        #Send traffic on tgb: openssl s_client -connect aria.microsoft.com:443 -msg
        cur_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        self.orig_version = getApplianceVersion(self.spsessions[0], 'full')
        pre_version = self.__getPreviousVersion()
        # if cur_version not in ['8.1.8', "8.1.9"]:
        #     self.step.genInfo('This test case only test 8.1.8 or 8.1.9')
        #     sys.exit(0)

        will_install_version = pre_version
        # if cur_version == "8.1.8":
        #     self.step.genInfo('Appliance spa is 8.1.8, will install 8.1.9 on the other appliance')
        #     will_install_version = "8.1.9"
        # else:
        #     self.step.genInfo('Appliance spa is 8.1.9, will install 8.1.8 on the other appliance')
        #     will_install_version = "8.1.8"

        spb_version = getApplianceVersion(self.spsessions[1], 'first_3d_str')
        if spb_version != will_install_version:
            latest_release_version = self.__getLatestReleaseImageVersion(will_install_version)
            self.installAppliance(latest_release_version)
            self.spsessions[1].execute("internal set modify - /cn/tunneld/portal/config/host value string portal.example.com")
            self.__reboot_appliance()

            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            spb_version = getApplianceVersion(self.spsessions[1], 'full')
            self.step.genInfo('Appliance spb version is %s' % spb_version)
            assert_true(will_install_version in spb_version)

            self.restoreLabels()
            configSubnetsSharing(self.spsessions[1], 'enable')
            configLocalSubnetsSharing(self.spsessions[1], 'enable')

        self.tunnel_name = self.createIPSecTunnels()

        self.step.genStep('Enable TCP Acceleration and SSL acceleration on the "Optimization policies"')
        #Default TCP acce and SSL acce is enable.
        self.configOptMap()
        self.configRoute()
        self.prepareCertificate()

    def configOptMap(self):
        # Configure Optimization Policy on both appliances:
        # Application: https
        # TCP Accel: True
        # Protocol Accel: ssl
        self.step.genStep('Add Optimization policy on both appliances.')
        for i, sess in enumerate(self.spsessions):
            # sess.execute('opt-map map1 20 match protocol ip any-ipv4 any-ipv4 app https dscp any vlan any')
            sess.execute('no opt-map map1 10')
            sess.execute('opt-map map1 20 match matchstr any')
            sess.execute('opt-map map1 20 set protocol-specific ssl network-memory balanced payload enable header enable tcp enable')
        time.sleep(6)

    def configRoute(self):
        self.spsessions[1].execute('route-map map1 10 comment ""')
        self.spsessions[1].execute('route-map map1 10 match matchstr application:https')
        self.spsessions[1].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.getOverlayTunnelName(self.spsessions[1]))

    def verifySslTraffic(self, exp_data):
        # Generate SSL Traffic via openssl s_client on client tg
        # Verify flow data are correct:
        # TCP Acceleration Configured, TCP Acceleration Status, SSL Acceleration Configured, SSL Acceleration Status
        # Certificates NOT installed:
        # spa : Yes, Yes, Yes, No          spb: Yes, Yes, Yes, No
        # Certificates installed:
        # spa: Yes, Yes, Yes, Yes          spb: Yes, Yes, Yes, Yes
        flows_ret = self.getFlowDetailRestByApplication(col=3, val=self.application_name, col2=27,
                                                        val2=self.tunnel_name, other_app="no")
        count = 0
        for flow_data in flows_ret:
            json_data = None
            if "Optimization" in list(flow_data['General'].keys()):
                json_data = flow_data['General']['Optimization']
            if "Optimization" in list(flow_data.keys()):
                json_data = flow_data['Optimization']['Optimization']

            self.step.genInfo(json_data)
            if 'TCP Acceleration Configured' in list(json_data.keys()):
                self.step.genInfo('%s,%s,%s,%s' % (
                    json_data['TCP Acceleration Configured'], json_data['TCP Acceleration Status'],
                    json_data['SSL Acceleration Configured'], json_data['SSL Acceleration Status']))
                if json_data['TCP Acceleration Configured'] == exp_data[0] and json_data[
                    'TCP Acceleration Status'] == exp_data[1] \
                        and json_data['SSL Acceleration Configured'] == exp_data[2] and json_data[
                    'SSL Acceleration Status'] == exp_data[3]:
                    count = count + 1
        assert_true(count == 2)

    def getFlowDetailRestByApplication(self, col=17, val='2401', col2=27, val2='', other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower() and val2.lower() in str(x[col2]).lower()]
        details = {}
        flows_ret = []
        for flow in flows:
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
            self.step.genInfo("Flow Detail Rest info: %s" % details)
            flows_ret.append(details)

        return flows_ret

    def test_ssl_proxy_Interoperability_140(self):
        #SSL_140
        self.step.genStep('Verify SSL and SaaS optimization with one appliance running on 8.1.8 and other on 8.1.9')
        self.startSSLFlows()

    def startSSLFlows(self):
        self.tga['tgsess'].execute("openssl s_server -cert %s -key %s -accept 443 -msg" % (self.crt_file, self.key_file))
        time.sleep(1)
        self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -CAfile %s &' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=2)
        time.sleep(2)
        self.tgb['tgsess'].execute('openssl s_client -connect %s:443 -CAfile %s &' % (self.tga['datapath_ip'].strip(), self.crt_file), timeout=2)

        self.verifySSLFlow()

    def verifySSLFlow(self):
        self.application_name = "https"
        self.verifySslTraffic(["Yes", "Yes", "Yes", "Yes"])

    def startSaaSFlows(self):
        self.tgb['tgsess'].execute('openssl s_client -connect %s:443 &' % self.saas_server, timeout=2)
        time.sleep(2)
        self.tgb['tgsess'].execute('openssl s_client -connect %s:443 &' % self.saas_server, timeout=2)

        self.verifySaaSFlow()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.tgs_info_tcpdump[0]['tgsess'].execute("killall -9 openssl")
            self.tgs_info_tcpdump[1]['tgsess'].execute("killall -9 openssl")

            self.step.genStep('Restore system on spb.')
            self.spsessions[1].execute("boot system next")
            self.spsessions[1].execute("wr m")
            self.spsessions[1].execute("reboot")
            session.waitForAppliancesToReboot([self.spsessions[1]])
            time.sleep(50)

            self.step.genStep('Remove Optimization policy on both appliances.')
            clearAllTgInfos(self.tgs_info)
            self.spsessions[0].close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)