// AI Generated Code by Deloitte + Cursor (BEGIN)
import { test, expect } from '@playwright/test';
import { resolveToscaString } from './resolve-buffers';
import {
  toscaClick,
  toscaFill,
  toscaExpectVisible,
  selfHealOptionsFromEnv,
} from '../../../helpers/tosca-resilient-actions';
import { locatorOverrides } from './locator-overrides';
import * as pl from './tosca-pl-variables';

const healOpts = selfHealOptionsFromEnv();

/**
 * Migrated from Tosca — C:\Users\rgavidi\Downloads\Smoke.tsu
 * Test case: Office Details
 * Self-healing locators (retries, fallbacks, optional force click) + locator-overrides.ts.
 */

test.describe("Office Details", () => {
  test.describe.configure({ mode: 'serial', timeout: 180_000 });
  test("steps 1-100", async ({ page }) => {
    // TODO: auth — storageState / login fixture
    await test.step("24: ", async () => {
      await toscaFill(page, "", pl.pl_TokenURL, locatorOverrides, healOpts);
    });
    await test.step("25: ", async () => {
      await toscaFill(page, "", "2000", locatorOverrides, healOpts);
    });
    await test.step("26: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("27: GrowthStageLink", async () => {
      await toscaFill(page, "GrowthStageLink", "https://author-p137202-e1381093.adobeaemcloud.com/", locatorOverrides, healOpts);
    });
    await test.step("28: GrowthQALink", async () => {
      await toscaFill(page, "GrowthQALink", "https://author-p137202-e1381091.adobeaemcloud.com/", locatorOverrides, healOpts);
    });
    await test.step("29: AUTHOR_STAGE", async () => {
      await toscaFill(page, "AUTHOR_STAGE", "http://authorstage.deloitte.com/", locatorOverrides, healOpts);
    });
    await test.step("30: AUTHOR_PROD", async () => {
      await toscaFill(page, "AUTHOR_PROD", "https://author.deloitte.com/", locatorOverrides, healOpts);
    });
    await test.step("31: Plinko_PUBLISH_STAGE", async () => {
      await toscaFill(page, "Plinko_PUBLISH_STAGE", "https://wwwstage.deloitte.com/", locatorOverrides, healOpts);
    });
    await test.step("32: AUTHOR_RQA", async () => {
      await toscaFill(page, "AUTHOR_RQA", "http://authorqa.deloitte.com/", locatorOverrides, healOpts);
    });
    await test.step("33: ", async () => {
      await toscaFill(page, "", "*Access*", locatorOverrides, healOpts);
    });
    await test.step("34: ", async () => {
      await toscaFill(page, "", "3000", locatorOverrides, healOpts);
    });
    await test.step("35: folder2", async () => {
      await toscaFill(page, "folder2", "ABC", locatorOverrides, healOpts);
    });
    await test.step("36: folder2", async () => {
      await toscaFill(page, "folder2", pl.pl_folder2, locatorOverrides, healOpts);
    });
    await test.step("37: folder3", async () => {
      await toscaFill(page, "folder3", "XYZ", locatorOverrides, healOpts);
    });
    await test.step("38: folder3", async () => {
      await toscaFill(page, "folder3", pl.pl_folder3, locatorOverrides, healOpts);
    });
    await test.step("39: CheckURL", async () => {
      await toscaFill(page, "CheckURL", pl.pl_URL, locatorOverrides, healOpts);
    });
    await test.step("40: ", async () => {
      await toscaFill(page, "", resolveToscaString(`${pl.pl_URL}\n\n/${pl.pl_folder1}/${pl.pl_folder2}/${pl.pl_folder3}`), locatorOverrides, healOpts);
    });
    await test.step("41: ", async () => {
      await toscaFill(page, "", "2000", locatorOverrides, healOpts);
    });
    await test.step("42: ", async () => {
      await toscaFill(page, "", "^\"{TAB}\"", locatorOverrides, healOpts);
    });
    await test.step("43: ", async () => {
      await toscaFill(page, "", "^w", locatorOverrides, healOpts);
    });
    await test.step("44: First", async () => {
      await toscaFill(page, "First", "XYZ", locatorOverrides, healOpts);
    });
    await test.step("45: First", async () => {
      await toscaFill(page, "First", pl.pl_PageProp1, locatorOverrides, healOpts);
    });
    await test.step("46: Second", async () => {
      await toscaFill(page, "Second", "XYZ", locatorOverrides, healOpts);
    });
    await test.step("47: Second", async () => {
      await toscaFill(page, "Second", pl.pl_PageProp2, locatorOverrides, healOpts);
    });
    await test.step("48: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("49: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("50: ", async () => {
      await toscaFill(page, "", "X", locatorOverrides, healOpts);
    });
    await test.step("51: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("52: ", async () => {
      await toscaFill(page, "", "X", locatorOverrides, healOpts);
    });
    await test.step("53: TimeStamp", async () => {
      await toscaFill(page, "TimeStamp", "{DATE[][][dHHmm]}", locatorOverrides, healOpts);
    });
    await test.step("54: SessionId", async () => {
      await toscaFill(page, "SessionId", resolveToscaString("Auto_{B[TimeStamp]}"), locatorOverrides, healOpts);
    });
    await test.step("55: Title", async () => {
      await toscaFill(page, "Title", resolveToscaString(`{B[SessionId]}_${pl.pl_Page}`), locatorOverrides, healOpts);
    });
    await test.step("56: Page", async () => {
      await toscaFill(page, "Page", "XYZ", locatorOverrides, healOpts);
    });
    await test.step("57: Page", async () => {
      await toscaFill(page, "Page", pl.pl_Page, locatorOverrides, healOpts);
    });
    await test.step("58: Name", async () => {
      await toscaFill(page, "Name", "XYZ", locatorOverrides, healOpts);
    });
    await test.step("59: Name", async () => {
      await toscaFill(page, "Name", pl.pl_Name + '{B[TimeStamp]}', locatorOverrides, healOpts);
    });
    await test.step("60: PageTitle", async () => {
      await toscaFill(page, "PageTitle", "AEM", locatorOverrides, healOpts);
    });
    await test.step("61: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("62: ", async () => {
      await toscaFill(page, "", "X", locatorOverrides, healOpts);
    });
    await test.step("63: ", async () => {
      await toscaFill(page, "", "X", locatorOverrides, healOpts);
    });
    await test.step("64: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("65: ", async () => {
      await toscaFill(page, "", resolveToscaString("{SENDKEYS[{B[Title]}]}"), locatorOverrides, healOpts);
    });
    await test.step("66: ", async () => {
      await toscaFill(page, "", resolveToscaString("{SENDKEYS[{B[Name]}]}"), locatorOverrides, healOpts);
    });
    await test.step("67: Template Names", async () => {
      await toscaFill(page, "Template Names", "Analysis,DI Analysis,Perspectives,DI Perspectives,Blog - Perspectives,Research,DI Research,Press release,Restricted Custom,Search results Page,Our Thinking, Generic Details,Careers Landing, Event Details,Multi-use filter, Generic Landing Page, Careers Details,  Capabilities Landing Template, VIP, Products Details, Capabilities Details,Product Landing Template , Capabilities Landing Template, Careers Landing V2, Campaign landing page: Storytelling homepage, Careers Details V2, Careers Landing V2,", locatorOverrides, healOpts);
    });
    await test.step("68: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("69: ", async () => {
      await toscaFill(page, "", "N/A", locatorOverrides, healOpts);
    });
    await test.step("70: Templates", async () => {
      await toscaFill(page, "Templates", "Premium event - sessions data", locatorOverrides, healOpts);
    });
    await test.step("71: Templates", async () => {
      await toscaFill(page, "Templates", "Premium events - filter, Premium events - main, Premium event - info, Event Details", locatorOverrides, healOpts);
    });
    await test.step("72: Templates", async () => {
      await toscaFill(page, "Templates", "Branded landing page - DI template\n, DI Home Page Template\n, DI Research Hubs Template\n, DI Search Template\n, DI Collection Template\n, DI Multimedia Template\n, Analysis,DI Analysis,Perspectives,DI Perspectives,Blog - Perspectives,Research,DI Research,Press release,Contact us,Submit RFP,Homepage,Who we are,Generic Content, Restricted Custom,Search results Page,Our Thinking,Our Thinking Landing, Industries Landing,\tAlliances Landing, Industries Details,What We Do Landing, Global office locations, ", locatorOverrides, healOpts);
    });
    await test.step("73: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("74: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("75: ", async () => {
      await toscaFill(page, "", "2000", locatorOverrides, healOpts);
    });
    await test.step("76: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("77: ", async () => {
      await toscaFill(page, "", "X", locatorOverrides, healOpts);
    });
    await test.step("78: ", async () => {
      await toscaFill(page, "", "X", locatorOverrides, healOpts);
    });
    await test.step("79: ", async () => {
      await toscaFill(page, "", "X", locatorOverrides, healOpts);
    });
    await test.step("80: ", async () => {
      await toscaFill(page, "", "X", locatorOverrides, healOpts);
    });
    await test.step("81: PageTitle", async () => {
      await toscaFill(page, "PageTitle", resolveToscaString("{B[Title]}"), locatorOverrides, healOpts);
    });
    await test.step("82: ElementIndex", async () => {
      await toscaFill(page, "ElementIndex", "X", locatorOverrides, healOpts);
    });
    await test.step("83: ElementIndex", async () => {
      await toscaFill(page, "ElementIndex", pl.pl_ElementIndex, locatorOverrides, healOpts);
    });
    await test.step("84: ComponentName", async () => {
      await toscaFill(page, "ComponentName", "X", locatorOverrides, healOpts);
    });
    await test.step("85: ComponentName", async () => {
      await toscaFill(page, "ComponentName", pl.pl_ComponentName, locatorOverrides, healOpts);
    });
    await test.step("86: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("87: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("88: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("89: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("90: ", async () => {
      await toscaFill(page, "", "4000", locatorOverrides, healOpts);
    });
    await test.step("91: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("92: ", async () => {
      await toscaFill(page, "", "X", locatorOverrides, healOpts);
    });
    await test.step("93: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("94: ", async () => {
      await toscaFill(page, "", pl.pl_ComponentName, locatorOverrides, healOpts);
    });
    await test.step("95: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("96: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("97: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("98: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("99: ", async () => {
      await toscaFill(page, "", "Video", locatorOverrides, healOpts);
    });
    await test.step("100: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
  });
  test("steps 101-200", async ({ page }) => {
    // TODO: auth — storageState / login fixture
    await test.step("101: ", async () => {
      await toscaFill(page, "", "Deloitte core", locatorOverrides, healOpts);
    });
    await test.step("102: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("103: ", async () => {
      await toscaFill(page, "", "Deloitte core", locatorOverrides, healOpts);
    });
    await test.step("104: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("105: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("106: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("107: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("108: ", async () => {
      await toscaFill(page, "", "Pull-quote (v3)", locatorOverrides, healOpts);
    });
    await test.step("109: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("110: ", async () => {
      await toscaFill(page, "", "DCOM Modern - Content", locatorOverrides, healOpts);
    });
    await test.step("111: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("112: ", async () => {
      await toscaFill(page, "", "DCOM Modern - Content", locatorOverrides, healOpts);
    });
    await test.step("113: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("114: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("115: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("116: ElementName", async () => {
      await toscaFill(page, "ElementName", "X", locatorOverrides, healOpts);
    });
    await test.step("117: ElementName", async () => {
      await toscaFill(page, "ElementName", pl.pl_ElementName, locatorOverrides, healOpts);
    });
    await test.step("118: ElementIndex", async () => {
      await toscaFill(page, "ElementIndex", "X", locatorOverrides, healOpts);
    });
    await test.step("119: ElementIndex", async () => {
      await toscaFill(page, "ElementIndex", pl.pl_ElementIndex, locatorOverrides, healOpts);
    });
    await test.step("120: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("121: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("122: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("123: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("124: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("125: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("126: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("127: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("128: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("129: ", async () => {
      await toscaFill(page, "", "4000", locatorOverrides, healOpts);
    });
    await test.step("130: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("131: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("132: ", async () => {
      await toscaFill(page, "", "X", locatorOverrides, healOpts);
    });
    await test.step("133: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("134: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("135: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("136: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("137: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("138: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("139: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("140: Path", async () => {
      await toscaFill(page, "Path", "X", locatorOverrides, healOpts);
    });
    await test.step("141: Path", async () => {
      await toscaFill(page, "Path", pl.pl_Breadcrumb, locatorOverrides, healOpts);
    });
    await test.step("142: Breadcrumb Font Colour", async () => {
      await toscaFill(page, "Breadcrumb Font Colour", "X", locatorOverrides, healOpts);
    });
    await test.step("143: Breadcrumb Font Colour", async () => {
      await toscaFill(page, "Breadcrumb Font Colour", pl.pl_Breadcrumb_Font_Colour, locatorOverrides, healOpts);
    });
    await test.step("144: ", async () => {
      await toscaFill(page, "", "5000", locatorOverrides, healOpts);
    });
    await test.step("145: ", async () => {
      await toscaFill(page, "", pl.pl_Breadcrumb_L1 + "*", locatorOverrides, healOpts);
    });
    await test.step("146: ", async () => {
      await toscaFill(page, "", pl.pl_Breadcrumb_L2, locatorOverrides, healOpts);
    });
    await test.step("147: ", async () => {
      await toscaFill(page, "", pl.pl_Breadcrumb_L3, locatorOverrides, healOpts);
    });
    await test.step("148: ", async () => {
      await toscaFill(page, "", pl.pl_Breadcrumb_L4, locatorOverrides, healOpts);
    });
    await test.step("149: ", async () => {
      await toscaFill(page, "", pl.pl_Breadcrumb_font, locatorOverrides, healOpts);
    });
    await test.step("150: ", async () => {
      await toscaFill(page, "", "Done", locatorOverrides, healOpts);
    });
    await test.step("151: Title1", async () => {
      await toscaFill(page, "Title1", pl.pl_Title, locatorOverrides, healOpts);
    });
    await test.step("152: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("153: ", async () => {
      await toscaFill(page, "", pl.pl_Title, locatorOverrides, healOpts);
    });
    await test.step("154: ", async () => {
      await toscaFill(page, "", resolveToscaString(`{SENDKEYS["${pl.pl_Link}"]}`), locatorOverrides, healOpts);
    });
    await test.step("155: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("156: ", async () => {
      await toscaFill(page, "", pl.pl_FontColor, locatorOverrides, healOpts);
    });
    await test.step("157: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("158: ", async () => {
      await toscaFill(page, "", "Fade", locatorOverrides, healOpts);
    });
    await test.step("159: ", async () => {
      await toscaFill(page, "", "Up", locatorOverrides, healOpts);
    });
    await test.step("160: ", async () => {
      await toscaFill(page, "", "Ease-in-out", locatorOverrides, healOpts);
    });
    await test.step("161: ", async () => {
      await toscaFill(page, "", "10", locatorOverrides, healOpts);
    });
    await test.step("162: ", async () => {
      await toscaFill(page, "", "20", locatorOverrides, healOpts);
    });
    await test.step("163: ", async () => {
      await toscaFill(page, "", "True", locatorOverrides, healOpts);
    });
    await test.step("164: ", async () => {
      await toscaFill(page, "", "Done", locatorOverrides, healOpts);
    });
    await test.step("165: Subtitle", async () => {
      await toscaFill(page, "Subtitle", "Located in the CBD, our Sydney office is the largest of Deloitte Australia\u2019s 14 offices across the country. Our team comprises over 3,000 Deloitte employees and over 360 partners providing audit, tax, consulting, risk and financial advisory services.", locatorOverrides, healOpts);
    });
    await test.step("166: Size", async () => {
      await toscaFill(page, "Size", "A", locatorOverrides, healOpts);
    });
    await test.step("167: Size", async () => {
      await toscaFill(page, "Size", pl.pl_Size, locatorOverrides, healOpts);
    });
    await test.step("168: ", async () => {
      await toscaFill(page, "", "1", locatorOverrides, healOpts);
    });
    await test.step("169: ", async () => {
      await toscaFill(page, "", pl.pl_Subtitle, locatorOverrides, healOpts);
    });
    await test.step("170: ", async () => {
      await toscaFill(page, "", "Done", locatorOverrides, healOpts);
    });
    await test.step("171: Text", async () => {
      await toscaFill(page, "Text", "Our ten year vision for Queensland is Confidently Queensland. This report outlines what Queensland could look like in 2027 when business, government and the community work together to leverage our greatest areas of opportunity: liveable communities, a diversified economy and inclusive growth.\r\n\r\nDeloitte Brisbane recognises that the nature of work, and how we do it, is changing. We are proud of our Workplace of the Future on Level 23 \u2013 27 of Riverside Centre in Eagle Street \u2013 at the heart of Bri", locatorOverrides, healOpts);
    });
    await test.step("172: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("173: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("174: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("175: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("176: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("177: ", async () => {
      // Tosca wait — replace with expect / networkidle / locator state
      await page.waitForTimeout(Number("True") || 1000);
    });
    await test.step("178: ", async () => {
      await toscaFill(page, "", resolveToscaString(`{SENDKEYS[${pl.pl_Text}]}`), locatorOverrides, healOpts);
    });
    await test.step("179: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("180: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("181: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("182: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("183: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("184: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("185: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("186: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("187: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("188: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("189: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("190: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("191: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("192: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("193: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("194: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("195: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("196: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("197: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("198: ", async () => {
      await toscaFill(page, "", pl.pl_AnchorID, locatorOverrides, healOpts);
    });
    await test.step("199: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("200: ", async () => {
      await toscaFill(page, "", "Fade", locatorOverrides, healOpts);
    });
  });
  test("steps 201-300", async ({ page }) => {
    // TODO: auth — storageState / login fixture
    await test.step("201: ", async () => {
      await toscaFill(page, "", "Up", locatorOverrides, healOpts);
    });
    await test.step("202: ", async () => {
      await toscaFill(page, "", "Ease-in-out", locatorOverrides, healOpts);
    });
    await test.step("203: ", async () => {
      await toscaFill(page, "", "10", locatorOverrides, healOpts);
    });
    await test.step("204: ", async () => {
      await toscaFill(page, "", "20", locatorOverrides, healOpts);
    });
    await test.step("205: ", async () => {
      await toscaFill(page, "", "True", locatorOverrides, healOpts);
    });
    await test.step("206: ", async () => {
      await toscaFill(page, "", "Done", locatorOverrides, healOpts);
    });
    await test.step("207: Label", async () => {
      await toscaFill(page, "Label", "Audit and Assurance", locatorOverrides, healOpts);
    });
    await test.step("208: LinkListTitle", async () => {
      await toscaFill(page, "LinkListTitle", "Our local offerings", locatorOverrides, healOpts);
    });
    await test.step("209: LinkDescription", async () => {
      await toscaFill(page, "LinkDescription", "Description", locatorOverrides, healOpts);
    });
    await test.step("210: ", async () => {
      await toscaFill(page, "", "3000", locatorOverrides, healOpts);
    });
    await test.step("211: ItemsCount", async () => {
      await toscaFill(page, "ItemsCount", pl.pl_ItemsCount, locatorOverrides, healOpts);
    });
    await test.step("212: Description", async () => {
      await toscaFill(page, "Description", pl.pl_Description, locatorOverrides, healOpts);
    });
    await test.step("213: Label", async () => {
      await toscaFill(page, "Label", pl.pl_Label, locatorOverrides, healOpts);
    });
    await test.step("214: Link", async () => {
      await toscaFill(page, "Link", pl.pl_Link_anchor, locatorOverrides, healOpts);
    });
    await test.step("215: LinkListTitle", async () => {
      await toscaFill(page, "LinkListTitle", pl.pl_LinkListTitle, locatorOverrides, healOpts);
    });
    await test.step("216: InitialText", async () => {
      await toscaFill(page, "InitialText", pl.pl_InitialText, locatorOverrides, healOpts);
    });
    await test.step("217: LinkItems", async () => {
      await toscaFill(page, "LinkItems", pl.pl_LinkItems, locatorOverrides, healOpts);
    });
    await test.step("218: ItemNo", async () => {
      await toscaFill(page, "ItemNo", "0", locatorOverrides, healOpts);
    });
    await test.step("219: Counter", async () => {
      await toscaFill(page, "Counter", "1", locatorOverrides, healOpts);
    });
    await test.step("220: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("221: ", async () => {
      await toscaFill(page, "", "Linklist1", locatorOverrides, healOpts);
    });
    await test.step("222: ", async () => {
      await toscaFill(page, "", "LinklistT", locatorOverrides, healOpts);
    });
    await test.step("223: ", async () => {
      await toscaFill(page, "", "False", locatorOverrides, healOpts);
    });
    await test.step("224: ", async () => {
      await toscaFill(page, "", "Linklist1", locatorOverrides, healOpts);
    });
    await test.step("225: ", async () => {
      await toscaFill(page, "", "LinklistT", locatorOverrides, healOpts);
    });
    await test.step("226: ", async () => {
      await toscaFill(page, "", "True", locatorOverrides, healOpts);
    });
    await test.step("227: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("228: ", async () => {
      await toscaFill(page, "", pl.pl_AnchorID, locatorOverrides, healOpts);
    });
    await test.step("229: ", async () => {
      await toscaFill(page, "", "Done", locatorOverrides, healOpts);
    });
    await test.step("230: ItemsDisplay", async () => {
      await toscaFill(page, "ItemsDisplay", "3", locatorOverrides, healOpts);
    });
    await test.step("231: PromoContainerHeading", async () => {
      await toscaFill(page, "PromoContainerHeading", "Offices locations in Brisbane (3)", locatorOverrides, healOpts);
    });
    await test.step("232: PromoContainerTitle", async () => {
      await toscaFill(page, "PromoContainerTitle", pl.pl_PromoContainerTitle, locatorOverrides, healOpts);
    });
    await test.step("233: Items to Disp", async () => {
      await toscaFill(page, "Items to Disp", pl.pl_Items_to_Disp, locatorOverrides, healOpts);
    });
    await test.step("234: ProfilePromostoDisp", async () => {
      await toscaFill(page, "ProfilePromostoDisp", pl.pl_ProfilePromostoDisp, locatorOverrides, healOpts);
    });
    await test.step("235: ProfileInitialView", async () => {
      await toscaFill(page, "ProfileInitialView", pl.pl_ProfileInitialView, locatorOverrides, healOpts);
    });
    await test.step("236: TotalRows", async () => {
      await toscaFill(page, "TotalRows", pl.pl_TotalRows, locatorOverrides, healOpts);
    });
    await test.step("237: TotalPromos", async () => {
      await toscaFill(page, "TotalPromos", pl.pl_TotalPromos, locatorOverrides, healOpts);
    });
    await test.step("238: ProfilePromosPerRow", async () => {
      await toscaFill(page, "ProfilePromosPerRow", pl.pl_ProfilePromosPerRow, locatorOverrides, healOpts);
    });
    await test.step("239: Rows", async () => {
      await toscaFill(page, "Rows", pl.pl_Rows, locatorOverrides, healOpts);
    });
    await test.step("240: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("241: ", async () => {
      await toscaFill(page, "", pl.pl_Items_to_Disp, locatorOverrides, healOpts);
    });
    await test.step("242: ", async () => {
      await toscaFill(page, "", "{ENTER}", locatorOverrides, healOpts);
    });
    await test.step("243: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("244: ", async () => {
      await toscaFill(page, "", pl.pl_Items_to_Disp_Initial, locatorOverrides, healOpts);
    });
    await test.step("245: ", async () => {
      await toscaFill(page, "", "{ENTER}", locatorOverrides, healOpts);
    });
    await test.step("246: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("247: ", async () => {
      await toscaFill(page, "", resolveToscaString("{B[ProfilePromosPerRow]}"), locatorOverrides, healOpts);
    });
    await test.step("248: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("249: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("250: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("251: ", async () => {
      await toscaFill(page, "", pl.pl_PromoLayout, locatorOverrides, healOpts);
    });
    await test.step("252: ", async () => {
      await toscaFill(page, "", pl.pl_Link_Label, locatorOverrides, healOpts);
    });
    await test.step("253: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("254: ", async () => {
      await toscaFill(page, "", pl.pl_ContentContainerRows, locatorOverrides, healOpts);
    });
    await test.step("255: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("256: ", async () => {
      await toscaFill(page, "", pl.pl_DynamicPromo, locatorOverrides, healOpts);
    });
    await test.step("257: ", async () => {
      await toscaFill(page, "", pl.pl_PromoLayout, locatorOverrides, healOpts);
    });
    await test.step("258: ", async () => {
      await toscaFill(page, "", pl.pl_ContentType, locatorOverrides, healOpts);
    });
    await test.step("259: ", async () => {
      await toscaFill(page, "", "Date", locatorOverrides, healOpts);
    });
    await test.step("260: ", async () => {
      await toscaFill(page, "", pl.pl_Rows, locatorOverrides, healOpts);
    });
    await test.step("261: ", async () => {
      await toscaFill(page, "", pl.pl_ContainerLocation, locatorOverrides, healOpts);
    });
    await test.step("262: ", async () => {
      await toscaFill(page, "", pl.pl_Display_Promos, locatorOverrides, healOpts);
    });
    await test.step("263: ", async () => {
      await toscaFill(page, "", pl.pl_ResponsiveProfilePromo, locatorOverrides, healOpts);
    });
    await test.step("264: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("265: ", async () => {
      await toscaFill(page, "", pl.pl_PromoContainerTitle, locatorOverrides, healOpts);
    });
    await test.step("266: ", async () => {
      await toscaFill(page, "", pl.pl_Subtitle, locatorOverrides, healOpts);
    });
    await test.step("267: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("268: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("269: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("270: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("271: ", async () => {
      await toscaFill(page, "", pl.pl_DisplayFilters, locatorOverrides, healOpts);
    });
    await test.step("272: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("273: ", async () => {
      await toscaFill(page, "", pl.pl_AnchorID, locatorOverrides, healOpts);
    });
    await test.step("274: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("275: ", async () => {
      await toscaFill(page, "", pl.pl_ComponentName, locatorOverrides, healOpts);
    });
    await test.step("276: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("277: ", async () => {
      await toscaFill(page, "", "Promo 1", locatorOverrides, healOpts);
    });
    await test.step("278: ", async () => {
      await toscaFill(page, "", "PromoT", locatorOverrides, healOpts);
    });
    await test.step("279: ", async () => {
      await toscaFill(page, "", "False", locatorOverrides, healOpts);
    });
    await test.step("280: ", async () => {
      await toscaFill(page, "", "Promo 2", locatorOverrides, healOpts);
    });
    await test.step("281: ", async () => {
      await toscaFill(page, "", "PromoT", locatorOverrides, healOpts);
    });
    await test.step("282: ", async () => {
      await toscaFill(page, "", "True", locatorOverrides, healOpts);
    });
    await test.step("283: ", async () => {
      await toscaFill(page, "", "Done", locatorOverrides, healOpts);
    });
    await test.step("284: OfficeDetails", async () => {
      await toscaFill(page, "OfficeDetails", "/content/dam/Deloitte/nyc---30-rock-(hq)", locatorOverrides, healOpts);
    });
    await test.step("285: ", async () => {
      await toscaFill(page, "", resolveToscaString(`{SENDKEYS[${pl.pl_OfficeLocation}]}{ENTER}`), locatorOverrides, healOpts);
    });
    await test.step("286: ", async () => {
      await toscaFill(page, "", pl.pl_OtherLocationsText, locatorOverrides, healOpts);
    });
    await test.step("287: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("288: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("289: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("290: ", async () => {
      await toscaFill(page, "", pl.pl_ID, locatorOverrides, healOpts);
    });
    await test.step("291: AttrName", async () => {
      await toscaFill(page, "AttrName", "X", locatorOverrides, healOpts);
    });
    await test.step("292: AttrName", async () => {
      await toscaFill(page, "AttrName", pl.pl_AttrName, locatorOverrides, healOpts);
    });
    await test.step("293: Tag", async () => {
      await toscaFill(page, "Tag", "1", locatorOverrides, healOpts);
    });
    await test.step("294: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("295: Tag", async () => {
      await toscaFill(page, "Tag", "2", locatorOverrides, healOpts);
    });
    await test.step("296: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("297: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("298: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("299: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("300: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
  });
  test("steps 301-400", async ({ page }) => {
    // TODO: auth — storageState / login fixture
    await test.step("301: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("302: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("303: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("304: ", async () => {
      await toscaFill(page, "", "Blog", locatorOverrides, healOpts);
    });
    await test.step("305: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("306: ", async () => {
      await toscaFill(page, "", "Perspectives", locatorOverrides, healOpts);
    });
    await test.step("307: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("308: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("309: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("310: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("311: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("312: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("313: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("314: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("315: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("316: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("317: Column", async () => {
      await toscaFill(page, "Column", "1", locatorOverrides, healOpts);
    });
    await test.step("318: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("319: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("320: ", async () => {
      // Buffer operation:  => Items Count
    });
    await test.step("321: Count", async () => {
      await toscaFill(page, "Count", "1", locatorOverrides, healOpts);
    });
    await test.step("322: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("323: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("324: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("325: Column", async () => {
      await toscaFill(page, "Column", "2", locatorOverrides, healOpts);
    });
    await test.step("326: Column", async () => {
      await toscaFill(page, "Column", "3", locatorOverrides, healOpts);
    });
    await test.step("327: Column", async () => {
      await toscaFill(page, "Column", "4", locatorOverrides, healOpts);
    });
    await test.step("328: Column", async () => {
      await toscaFill(page, "Column", "5", locatorOverrides, healOpts);
    });
    await test.step("329: Column", async () => {
      await toscaFill(page, "Column", "6", locatorOverrides, healOpts);
    });
    await test.step("330: Column", async () => {
      await toscaFill(page, "Column", "7", locatorOverrides, healOpts);
    });
    await test.step("331: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("332: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("333: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("334: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("335: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("336: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("337: ", async () => {
      // input:  [Entities.json]
    });
    await test.step("338: ", async () => {
      await toscaFill(page, "", "X", locatorOverrides, healOpts);
    });
    await test.step("339: ", async () => {
      await toscaFill(page, "", "Done", locatorOverrides, healOpts);
    });
    await test.step("340: OfficeDetails", async () => {
      await toscaFill(page, "OfficeDetails", "/content/dam/Deloitte/nyc---30-rock-(hq)", locatorOverrides, healOpts);
    });
    await test.step("341: OfficeDetails", async () => {
      await toscaFill(page, "OfficeDetails", "/content/dam/Deloitte/nyc---30-rock-(hq)", locatorOverrides, healOpts);
    });
    await test.step("342: Index", async () => {
      await toscaFill(page, "Index", pl.pl_Index, locatorOverrides, healOpts);
    });
    await test.step("343: BgType", async () => {
      await toscaFill(page, "BgType", pl.pl_BgType, locatorOverrides, healOpts);
    });
    await test.step("344: StyleBgType", async () => {
      await toscaFill(page, "StyleBgType", pl.pl_StyleBgType, locatorOverrides, healOpts);
    });
    await test.step("345: ImagePathCount", async () => {
      await toscaFill(page, "ImagePathCount", pl.pl_ImagePathCount, locatorOverrides, healOpts);
    });
    await test.step("346: FallbackIndex", async () => {
      await toscaFill(page, "FallbackIndex", "X", locatorOverrides, healOpts);
    });
    await test.step("347: FallbackIndex", async () => {
      await toscaFill(page, "FallbackIndex", "1", locatorOverrides, healOpts);
    });
    await test.step("348: FallbackIndex", async () => {
      await toscaFill(page, "FallbackIndex", "2", locatorOverrides, healOpts);
    });
    await test.step("349: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("350: ", async () => {
      // Verify step missing field label — refine locator
    });
    await test.step("351: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("352: ", async () => {
      await toscaFill(page, "", pl.pl_MobImage, locatorOverrides, healOpts);
    });
    await test.step("353: ", async () => {
      await toscaFill(page, "", pl.pl_Container_layout, locatorOverrides, healOpts);
    });
    await test.step("354: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("355: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("356: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("357: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("358: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("359: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("360: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("361: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("362: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("363: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("364: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("365: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("366: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("367: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("368: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("369: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("370: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("371: Counter", async () => {
      await toscaFill(page, "Counter", "1", locatorOverrides, healOpts);
    });
    await test.step("372: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("373: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("374: Counter", async () => {
      await toscaFill(page, "Counter", resolveToscaString("{MATH[{B[Counter]}+1]}"), locatorOverrides, healOpts);
    });
    await test.step("375: Counter", async () => {
      await toscaFill(page, "Counter", "1", locatorOverrides, healOpts);
    });
    await test.step("376: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("377: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("378: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("379: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("380: ", async () => {
      // Click (Tosca): 
      await toscaClick(page, "TODO", locatorOverrides, healOpts);
    });
    await test.step("381: ", async () => {
      await toscaFill(page, "", pl.pl_Container_layout, locatorOverrides, healOpts);
    });
    await test.step("382: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("383: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("384: ", async () => {
      await toscaClick(page, "button", locatorOverrides, healOpts);
    });
    await test.step("385: ", async () => {
      await toscaFill(page, "", pl.pl_BackgroundStyle, locatorOverrides, healOpts);
    });
    await test.step("386: ", async () => {
      await toscaFill(page, "", pl.pl_Hide_Container, locatorOverrides, healOpts);
    });
    await test.step("387: ", async () => {
      await toscaFill(page, "", pl.pl_ImgType, locatorOverrides, healOpts);
    });
    await test.step("388: ", async () => {
      await toscaFill(page, "", pl.pl_BannerSize, locatorOverrides, healOpts);
    });
    await test.step("389: ", async () => {
      await toscaFill(page, "", pl.pl_Gradient_Overlay, locatorOverrides, healOpts);
    });
    await test.step("390: ", async () => {
      await toscaFill(page, "", pl.pl_Background_color, locatorOverrides, healOpts);
    });
    await test.step("391: ", async () => {
      await toscaFill(page, "", pl.pl_Content_Alignment, locatorOverrides, healOpts);
    });
    await test.step("392: ", async () => {
      await toscaFill(page, "", "Done", locatorOverrides, healOpts);
    });
    await test.step("393: PromoTitle", async () => {
      await toscaFill(page, "PromoTitle", pl.pl_PromoTitle, locatorOverrides, healOpts);
    });
    await test.step("394: PromoDescription", async () => {
      await toscaFill(page, "PromoDescription", pl.pl_PromoDescription, locatorOverrides, healOpts);
    });
    await test.step("395: Link Label", async () => {
      await toscaFill(page, "Link Label", pl.pl_Link_Label, locatorOverrides, healOpts);
    });
    await test.step("396: PromoSubtitle", async () => {
      await toscaFill(page, "PromoSubtitle", pl.pl_Subtitle, locatorOverrides, healOpts);
    });
    await test.step("397: DescIndex", async () => {
      await toscaFill(page, "DescIndex", "1", locatorOverrides, healOpts);
    });
    await test.step("398: PromoLink", async () => {
      await toscaFill(page, "PromoLink", pl.pl_Link, locatorOverrides, healOpts);
    });
    await test.step("399: ", async () => {
      await toscaFill(page, "", pl.pl_EnableModal, locatorOverrides, healOpts);
    });
    await test.step("400: ", async () => {
      await toscaFill(page, "", pl.pl_Display_Link_as_button, locatorOverrides, healOpts);
    });
  });
});
// AI Generated Code by Deloitte + Cursor (END)
