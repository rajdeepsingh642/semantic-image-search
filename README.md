# Semantic Image Search System

🔍 **AI-powered image search using CLIP embeddings and OpenSearch**

## 🚀 Features

- **Semantic Search**: Find visually similar images using AI
- **CLIP Embeddings**: 512-dimensional vector representations
- **OpenSearch Integration**: Scalable vector database
- **REST API**: Simple HTTP endpoints for indexing and search
- **Bulk Processing**: Support for multiple image uploads
- **Real-time Search**: Fast KNN similarity search

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Client App    │───▶│     n8n          │───▶│  OpenSearch     │
│  (Upload/Search)│    │   Workflows      │    │   Vector DB     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │                         │
                              ▼                         ▼
                       ┌──────────────────┐    ┌─────────────────┐
                       │  CLIP Service    │    │   Image Files   │
                       │  (Port 8001)     │    │  (Uploads Dir)  │
                       └──────────────────┘    └─────────────────┘
```

## 📋 Prerequisites

- Python 3.11+
- Docker & Docker Compose
- OpenSearch Cluster
- n8n (Self-hosted)

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/semantic-image-search.git
cd semantic-image-search
```

### 2. Setup CLIP Service
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the service
uvicorn main:app --host 0.0.0.0 --port 8001
```

### 3. Setup OpenSearch
```bash
# Using Docker Compose
docker-compose up -d opensearch
```

### 4. Configure n8n
- Import `n8n_indexing_workflow.json`
- Import `n8n_search_workflow.json`
- Update OpenSearch credentials in both workflows
- Set webhook URLs as needed

## 📡 API Usage

### Index an Image
```bash
curl -X POST \
  -F "data=@path/to/your/image.jpg" \
  http://your-n8n-server/webhook/index-images
```

### Search Similar Images
```bash
curl -X POST \
  -F "data=@path/to/query/image.jpg" \
  http://your-n8n-server/webhook/search-similar
```

### Direct CLIP Service (for testing)
```bash
curl -X POST \
  -F "file=@path/to/image.jpg" \
  http://localhost:8001/embed
```

## 🧠 Understanding Embeddings

The system uses **CLIP (Contrastive Language-Image Pre-training)** to convert images into 512-dimensional vectors. These embeddings capture semantic meaning, allowing the system to find visually similar images even if they're not pixel-perfect matches.

### Vector Properties:
- **Dimensions**: 512
- **Model**: CLIP ViT-B/32
- **Normalization**: L2 normalized
- **Similarity**: Cosine similarity

## 🗄️ OpenSearch Schema

```json
{
  "mappings": {
    "properties": {
      "image_id": {"type": "keyword"},
      "image_url": {"type": "keyword"},
      "created_at": {"type": "date"},
      "embedding": {
        "type": "knn_vector",
        "dimension": 512,
        "method": {
          "name": "hnsw",
          "space_type": "l2",
          "engine": "nmslib"
        }
      }
    }
  }
}
```

## 📊 Example Response

```json
{
  "hits": {
    "total": {"value": 11, "relation": "eq"},
    "max_score": 0.99999976,
    "hits": [
      {
        "_score": 0.99999976,
        "_source": {
          "image_id": "car1.jpg",
          "image_url": "http://example.com/uploads/car1.jpg",
          "created_at": "2026-03-16T13:17:45.690+05:30"
        }
      }
    ]
  }
}
```

## 🚀 Bulk Import

```bash
#!/bin/bash
for file in test_images/*.jpg; do
  echo "Processing: $file"
  curl -X POST -F "data=@$file" \
    http://your-n8n-server/webhook/index-images
  sleep 0.5
done
```

## 🔧 Configuration

### Environment Variables
```bash
# CLIP Service
PORT=8001
HOST=0.0.0.0

# OpenSearch
OPENSEARCH_HOST=192.168.1.98
OPENSEARCH_PORT=9200
OPENSEARCH_USER=admin
OPENSEARCH_PASSWORD=your_password

# n8n
N8N_HOST=192.168.1.98
N8N_PORT=5678
```

### n8n Workflow Settings
- **OpenSearch URL**: `https://your-opensearch-host:9200`
- **Authentication**: Basic Auth
- **SSL**: Enable "Ignore SSL Issues" for self-signed certificates
- **Binary Mapping**: Use `data:file` for CLIP service

## 📈 Performance

| Metric | Value |
|--------|-------|
| Embedding Generation | 200-500ms per image |
| Search Time | 10-50ms (1000 images) |
| Memory Usage | ~2GB (CLIP model) |
| Index Size | ~4KB per image |

## 🐛 Troubleshooting

### Common Issues

1. **"Field required" error**
   - Check binary property mapping (`data:file`)
   - Ensure "Send Binary Data" is enabled

2. **SSL Certificate errors**
   - Enable "Ignore SSL Issues" in HTTP nodes
   - Or use valid certificates

3. **No search results**
   - Verify images are indexed
   - Check OpenSearch cluster health

### Debug Commands
```bash
# Check CLIP service
curl http://localhost:8001/health

# Check OpenSearch
curl -k -u admin:password https://your-host:9200/_cluster/health

# Count indexed documents
curl -k -u admin:password https://your-host:9200/image_semantic/_count
```

## 📚 Documentation

- [Complete Technical Guide](./SEMANTIC_IMAGE_SEARCH_GUIDE.md) - Detailed system documentation
- [API Reference](./docs/api.md) - Complete API documentation
- [Deployment Guide](./docs/deployment.md) - Production deployment instructions

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [OpenAI CLIP](https://github.com/openai/CLIP) - For the amazing multimodal model
- [OpenSearch](https://opensearch.org/) - For the vector database
- [n8n](https://n8n.io/) - For workflow automation
- [FastAPI](https://fastapi.tiangolo.com/) - For the API framework

## 📞 Support

If you have any questions or need help, please:
- Open an [Issue](https://github.com/yourusername/semantic-image-search/issues)
- Check the [Documentation](./SEMANTIC_IMAGE_SEARCH_GUIDE.md)
- Join our [Discussions](https://github.com/yourusername/semantic-image-search/discussions)

---

⭐ If this project helped you, please give it a star!
