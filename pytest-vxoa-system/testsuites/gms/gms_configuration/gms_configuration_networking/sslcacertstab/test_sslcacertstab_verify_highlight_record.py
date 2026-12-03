import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcacertstab,
    pytest.mark.test_sslcacertstabVerifyHighlight
]
class TestSslcacertstabVerifyHighlight(ReportEditHighlightTemp, unittest.TestCase):
    """
    Verify highlight record can be selected correctly in new window after edit icon is clicked--SSL CA Certificates.
    author: bdong
    """
    def init(self):
        self.report = SslCaCertsTab()
        self.key_header = [self.report.el['table issued_to']]

    def addRecord(self):
        self.step.genStep('Add some test records.')
        rest_dt = {
                    "config": {
                        "auth": {
                            "fdaf34f4e5627cf238924f89d8a5e3d2": {
                                "cert":"-----BEGIN CERTIFICATE-----\nMIICujCCAiOgAwIBAgIJAISJC0KQHWS9MA0GCSqGSIb3DQEBBAUAMHYxCzAJBgNV\nBAYTAlVTMRMwEQYDVQQIDApDYWxpZm9ybmlhMREwDwYDVQQHDAhTYW4gSm9zZTEc\nMBoGA1UECgwTU2lsdmVyIFBlYWsgU3lzdGVtczELMAkGA1UECwwCUUExFDASBgNV\nBAMMC2NhXzEwMjRfbWQ1MB4XDTE1MDMwNTA2MjgxMFoXDTI1MDMwMjA2MjgxMFow\ndjELMAkGA1UEBhMCVVMxEzARBgNVBAgMCkNhbGlmb3JuaWExETAPBgNVBAcMCFNh\nbiBKb3NlMRwwGgYDVQQKDBNTaWx2ZXIgUGVhayBTeXN0ZW1zMQswCQYDVQQLDAJR\nQTEUMBIGA1UEAwwLY2FfMTAyNF9tZDUwgZ8wDQYJKoZIhvcNAQEBBQADgY0AMIGJ\nAoGBANW9xBgk6WgyxMJlx28AqFGRQ35rZJgVS5pniT3Fp98rt+UJsiIusHX3nEqH\ndBoeuBiCVYF6tO/+VDjwyIJaHJfS5ulz7X3OrR5dVGT780IDEi2T8tQj2P10c6+k\nCuR/SuAY8pmG/B18FousKw9B0dHtpE9OC/S4JICXBEUHShCnAgMBAAGjUDBOMB0G\nA1UdDgQWBBQjDqDGX5ER7MDApg3w+R8/HeJqLDAfBgNVHSMEGDAWgBQjDqDGX5ER\n7MDApg3w+R8/HeJqLDAMBgNVHRMEBTADAQH/MA0GCSqGSIb3DQEBBAUAA4GBAGNy\n4tmeDSVtyJTs2H0SyloxLBcyORnGo0AuH8oX44LFaUr6YqIHlmvb/y79R8nSK0rU\nqxhMocJ/JTj1kMdSQuAy9Myfmea75wEghrQxNJb+AAYTHwps+zuAxlo8uOLDc9eI\nvuItdSoN2qjwtb1eljvgDE1lrZPIIwDZEwZ43XlA\n-----END CERTIFICATE-----\n"
                            },
                            "104bc5c155320eca607d7e851d4ba9e0":{
                                "cert":"-----BEGIN CERTIFICATE-----\nMIICvDCCAiWgAwIBAgIJAMwq3nUvovG0MA0GCSqGSIb3DQEBBQUAMHcxCzAJBgNV\nBAYTAlVTMRMwEQYDVQQIDApDYWxpZm9ybmlhMREwDwYDVQQHDAhTYW4gSm9zZTEc\nMBoGA1UECgwTU2lsdmVyIFBlYWsgU3lzdGVtczELMAkGA1UECwwCUUExFTATBgNV\nBAMMDGNhXzEwMjRfc2hhMTAeFw0xNTAzMDUwNjI4NDRaFw0yNTAzMDIwNjI4NDRa\nMHcxCzAJBgNVBAYTAlVTMRMwEQYDVQQIDApDYWxpZm9ybmlhMREwDwYDVQQHDAhT\nYW4gSm9zZTEcMBoGA1UECgwTU2lsdmVyIFBlYWsgU3lzdGVtczELMAkGA1UECwwC\nUUExFTATBgNVBAMMDGNhXzEwMjRfc2hhMTCBnzANBgkqhkiG9w0BAQEFAAOBjQAw\ngYkCgYEA0H5hHDiLwTzefhpQ8uaf0bL4Yst9S9Vtw2joGWyyLEOPR0wJFlRnuEnh\nyBghlfJA9jqCIeV6/IiTvNlFoHW3LalH+NQT6gX1gaOxDeVgiPf3tgTWxwVZb5Br\njnQ/wPHI27Htww6+c09BsfgHmL49fPif6FZFBraSEeuPFyhEwWUCAwEAAaNQME4w\nHQYDVR0OBBYEFCkf8pvGcmZz7MfoKJ3P++hgFG8rMB8GA1UdIwQYMBaAFCkf8pvG\ncmZz7MfoKJ3P++hgFG8rMAwGA1UdEwQFMAMBAf8wDQYJKoZIhvcNAQEFBQADgYEA\nTXbhwmkAVM4ETm39Pvq3vLBxM7aowNrSZI9UjOYt0lopuEF6g6gL9b03SkJQvzlk\nFF8GRSotl1JZhefKDAhL/lkT8bo73dFH+QPF2J/YyK3zAruffzFR/27bIPOjgLKk\nQ/XxH/ck3iiWiHvvwV40uZrbPkvRaoWVh6OBlsf8CG0=\n-----END CERTIFICATE-----\n"
                            }
                        }
                    }
                }
        appliancePost(RestURL.SSLCACERTS, rest_dt)

    def deleteRecord(self):
        self.step.genStep('Delete the test record.')
        rest_dt = {"config": {"auth": {}}}
        appliancePost(RestURL.SSLCACERTS, rest_dt)

    def test_SslcacertstabVerifyHighlight(self):
        self.reportEditHighlightTemp()
