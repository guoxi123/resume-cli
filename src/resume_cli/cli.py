import click
import json
from .pdf_parser import parse_pdf, PDFParseError
from .ai_extractor import AIExtractor, AIError
from .resume_matcher import ResumeMatcher, MatcherError
from .utils.logger import setup_logger
from dotenv import load_dotenv

logger = setup_logger()
load_dotenv()

def save_output(data, output_path):
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"结果已保存到: {output_path}")
    except Exception as e:
        logger.error(f"保存结果失败: {str(e)}")
        raise click.ClickException(f"保存结果失败: {str(e)}")


@click.group()
def cli():
    pass


@cli.command(help="解析 PDF 简历并提取文本内容")
@click.argument('pdf_path', type=click.Path(exists=False))
@click.option('--output', '-o', type=click.Path(), help="保存结果到文件")
def parse(pdf_path, output):
    try:
        logger.info(f"开始解析 PDF: {pdf_path}")
        text = parse_pdf(pdf_path)
        logger.info("PDF 解析成功")
        
        if output:
            save_output({"text": text}, output)
        else:
            click.echo(text)
            
    except PDFParseError as e:
        logger.error(f"PDF 解析错误: {str(e)}")
        raise click.ClickException(str(e))
    except Exception as e:
        logger.error(f"未知错误: {str(e)}")
        raise click.ClickException(f"未知错误: {str(e)}")


@cli.command(help="调用 AI 从简历中提取结构化信息")
@click.argument('pdf_path', type=click.Path(exists=False))
@click.option('--output', '-o', type=click.Path(), help="保存结果到文件")
@click.option('--mock', is_flag=True, help="使用 mock 模式（不调用真实 AI）")
def extract(pdf_path, output, mock):
    try:
        logger.info(f"开始提取简历信息: {pdf_path}")
        logger.info(f"使用 mock 模式: {mock}")
        
        resume_text = parse_pdf(pdf_path)
        extractor = AIExtractor(mock=mock)
        result = extractor.extract_info(resume_text)
        
        logger.info("信息提取成功")
        
        output_json = json.dumps(result, ensure_ascii=False, indent=2)
        
        if output:
            save_output(result, output)
        else:
            click.echo(output_json)
            
    except PDFParseError as e:
        logger.error(f"PDF 解析错误: {str(e)}")
        raise click.ClickException(str(e))
    except AIError as e:
        logger.error(f"AI 提取错误: {str(e)}")
        raise click.ClickException(str(e))
    except Exception as e:
        logger.error(f"未知错误: {str(e)}")
        raise click.ClickException(f"未知错误: {str(e)}")


@cli.command(help="调用 AI 进行简历与 JD 的匹配评分")
@click.argument('pdf_path', type=click.Path(exists=False))
@click.option('--jd', required=True, type=click.Path(exists=False), help="JD 文件路径")
@click.option('--output', '-o', type=click.Path(), help="保存结果到文件")
@click.option('--mock', is_flag=True, help="使用 mock 模式（不调用真实 AI）")
def score(pdf_path, jd, output, mock):
    try:
        logger.info(f"开始简历匹配评分: {pdf_path}")
        logger.info(f"JD 文件: {jd}")
        logger.info(f"使用 mock 模式: {mock}")
        
        resume_text = parse_pdf(pdf_path)
        
        matcher = ResumeMatcher(mock=mock)
        jd_text = matcher.read_jd(jd)
        
        result = matcher.match(resume_text, jd_text)
        
        logger.info("匹配评分完成")
        
        output_json = json.dumps(result, ensure_ascii=False, indent=2)
        
        if output:
            save_output(result, output)
        else:
            click.echo(output_json)
            
    except PDFParseError as e:
        logger.error(f"PDF 解析错误: {str(e)}")
        raise click.ClickException(str(e))
    except MatcherError as e:
        logger.error(f"匹配评分错误: {str(e)}")
        raise click.ClickException(str(e))
    except Exception as e:
        logger.error(f"未知错误: {str(e)}")
        raise click.ClickException(f"未知错误: {str(e)}")


if __name__ == '__main__':
    cli()