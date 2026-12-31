# Object storage

S3, GCS, Alibaba OSS and similar. For files and big values that are written once and read whole. It has no transactions with your database and no real search.

**The row is the truth, the object is the content.** The database knows the owner, the state, the size, the checksum and the key. Never list a bucket to answer a user.

## Key

- The server makes it: `<tenant>/<thing>/<id>/<version>`, with a random or hashed ID. Never the file name of the user: keep that in the row.
- No personal data in the key. Names can leak through logs and links.
- An object does not change. New content is a new key, and then the row points to it. So caches are never wrong, and going back is easy.
- At high traffic, no date or counter at the start. OSS and others split by the beginning of the key, and all new writes hit one part. Check the limit of your provider.

## Cases

| Case | Do | Avoid |
|---|---|---|
| Upload | Row `pending`, then a signed link for a few minutes with a fixed key, type and size. Then look at the object, check it, and set the row to `ready` | To trust the client that says "done", or to serve a file that nobody checked |
| Delete | Mark the row, a job deletes the object, then the row goes | Object first: the row then points to nothing |
| Left over objects | A job compares rows and objects, with a waiting time so that running uploads survive. A rule of the bucket ends unfinished uploads in parts | To delete on the first difference |
| Two writers | A write with a condition, such as `If-None-Match`, where the provider has it | To expect a lock. The last write wins |
| Private file | Private bucket, access checked in the app, then a short signed link | A public bucket with a "secret" name |
| Many tiny files | Pack them, or use the database | Millions of objects of a few bytes: you pay for each request |

Set for each bucket: public access blocked, encryption, versions or a delay before the final delete, how long each prefix is kept, and the region that the law asks for.

Sources: S3 on [consistency](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html), [conditional writes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html), [security](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html) and [unfinished uploads](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpu-abort-incomplete-mpu-lifecycle-config.html), [OSS performance](https://www.alibabacloud.com/help/en/oss/user-guide/oss-performance-best-practices), [GCS best practices](https://docs.cloud.google.com/storage/docs/best-practices). The upload with a pending row is common practice, for example at [Neon](https://neon.com/faqs/keep-postgres-metadata-in-sync-with-bucket).
