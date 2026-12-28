# The role the template sync workflow (templates.yml) assumes through GitHub's OIDC token. Only jobs
# in this repository's GitHub environment get it, so pull requests, forks among them, never do. It can
# only replace templates/catalog.json and write template covers under templates/covers/ and template assets
# under templates/assets/ in the assets bucket.

data "aws_iam_openid_connect_provider" "github" {
  url = "https://token.actions.githubusercontent.com"
}

data "aws_iam_policy_document" "template_sync_trust" {
  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [data.aws_iam_openid_connect_provider.github.arn]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:sub"
      values   = ["repo:${var.github_repository}:environment:${var.github_environment}"]
    }
  }
}

resource "aws_iam_role" "template_sync" {
  name                 = "agent-factorio-template-sync"
  assume_role_policy   = data.aws_iam_policy_document.template_sync_trust.json
  max_session_duration = 3600
}

data "aws_iam_policy_document" "template_sync" {
  statement {
    sid       = "PutTemplateCatalog"
    actions   = ["s3:PutObject"]
    resources = ["arn:aws:s3:::${var.assets_bucket}/templates/catalog.json"]
  }

  statement {
    sid       = "PutTemplateCovers"
    actions   = ["s3:PutObject"]
    resources = ["arn:aws:s3:::${var.assets_bucket}/templates/covers/*"]
  }

  statement {
    sid       = "PutTemplateAssets"
    actions   = ["s3:PutObject"]
    resources = ["arn:aws:s3:::${var.assets_bucket}/templates/assets/*"]
  }
}

resource "aws_iam_role_policy" "template_sync" {
  name   = "template-catalog-upload"
  role   = aws_iam_role.template_sync.id
  policy = data.aws_iam_policy_document.template_sync.json
}
