import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.common_criteria_cert_temp import *


pytestmark = [
    pytest.mark.common_criteria,
    pytest.mark.common_criteria_ocsp,
    pytest.mark.common_criteria_ec_ipsec,
    pytest.mark.test_vxoa_24_cc_ocsp_verify_OCSP_responder_is_not_reachable
]
class test_vxoa_24_cc_ocsp_verify_OCSP_responder_is_not_reachable(common_criteria_cert_temp, TestCase):
    """
    JIRA_ID: VXOA-74358
    author: sselvarajan
    Category/group:Common Criteria
    Feature:Common Criteria- OCSP
    Supported version: 9.4.x
    Description: To verify OCSP responders in server's chain is not reachable
    Test Steps:
        1.CC mode needs to be enabled on the orch and the appliance
        2. End entity certificates need to be present for the appliances
        Step 1&2 are the pre-requisites done in test_setup.
        3. Generate new CSR for the appliance.
        4. Bring OCSP responder unreachable by stopping it.
        5. Upload the end entity certificate.
        7. Check if the UI allows upload of the certificate.
    Expected Result:
        Orchestrator should allow the upload of the certificate when the responder is not present. It does fail-safe.
    """

    def init(self):
        self.nw_label = "TC24_" + self.default_labels[0]
        self.nw_cn = "TC24_" + self.default_cn[0]
        self.conf_file = "tc24_validation.conf"

    def test_vxoa_24_cc_ocsp_verify_OCSP_responder_is_not_reachable(self):
        # gms_cli_session = gmsCliHelper.createGmsCliSession(user="root", password="<set-gms-root-password>")
        self.step.genStep("Create new end-entity certificate in appliance {}".format(self.spsessions[0].hostname))
        self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label,
                                        common_name=self.nw_cn, san=self.san)
        time.sleep(60)
        self.step.genStep("Generate validation.conf without OCSP URL")
        data = """
                [ ca ]
                default_ca = ca_default

                [ ca_default ]
                dir = ./demoCA
                certs = \$dir
                new_certs_dir = \$dir/newcerts
                database = \$dir/index.txt
                serial = \$dir/serial
                RANDFILE = \$dir/ca.db.rand
                default_days = 365
                default_crl_days = 30
                default_md = sha256
                preserve = yes
                email_in_dn = no
                policy = generic_policy

                [ generic_policy ]
                countryName = optional
                stateOrProvinceName = optional
                localityName = optional
                organizationName = optional
                organizationalUnitName = optional
                commonName = optional
                emailAddress = optional

                [v3_end_ent]
                extendedKeyUsage = serverAuth, clientAuth, codeSigning, OCSPSigning
                keyUsage = critical, digitalSignature, keyEncipherment
                subjectAltName = IP:{}
                subjectKeyIdentifier=hash
                authorityKeyIdentifier=keyid,issuer
                authorityInfoAccess = OCSP;URI:{}
                """.format(self.gms_ip, ("http://" + lab_credentials.get('ip_2199') + ":8090"))
        self.tg_ses[0].execute("cd /root/CA_Setup/intCA_dir")
        self.tg_ses[0].execute("echo -e \"{}\" > {}".format(data, self.conf_file))
        self.tg_ses[0].execute("sed -i \"s/ //g\" {}".format(self.conf_file))
        self.step.genStep("Bringing down OCSP responder")
        self.stop_ocsp_server(self.tg_ses[0])
        self.step.genStep("Uploading end-entity cert when OCSP responder is unreachable should be allowed")
        self.sign_csr_and_upload(self.tg_ses[0], self.nw_label, appliance=self.spsessions[0].hostname,
                                 conf_file=self.conf_file)

    def tearDown(self):
        try:
            self.step.genStep("Making OCSP responder up")
            self.restart_ocsp_responder(self.tg_ses[0])
            self.step.genInfo("TESTCASE[24] TEARDOWN: Delete and end-entity cert {}".format(self.nw_label))
            self.generate_csr_for_appliance(self.nepk_list[0], label=self.nw_label, delete=True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
